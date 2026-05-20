"""
Task Synchronization Module for Multi-Device Collaboration
"""

import asyncio
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
import json


class TaskStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskStep(Enum):
    LITERATURE = "literature"
    ANALYSIS = "analysis"
    EXPERIMENT = "experiment"
    PAPER = "paper"


@dataclass
class TaskRecord:
    task_id: str
    topic: str
    status: TaskStatus
    progress: int = 0
    current_step: Optional[TaskStep] = None
    source_device: str = ""
    target_devices: List[str] = field(default_factory=list)
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    results: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None
    pipeline_config: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DeviceInfo:
    device_id: str
    device_name: str
    device_type: str
    paired_devices: List[str] = field(default_factory=list)
    is_online: bool = False
    last_active: datetime = field(default_factory=datetime.now)


class TaskSyncManager:
    def __init__(self, data_dir: str = "sync_data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        self.tasks: Dict[str, TaskRecord] = {}
        self.devices: Dict[str, DeviceInfo] = {}
        self.task_subscribers: Dict[str, List[asyncio.Queue]] = {}
        self._load_data()
        
        self._lock = asyncio.Lock()
    
    def _load_data(self):
        tasks_file = self.data_dir / "tasks.json"
        devices_file = self.data_dir / "devices.json"
        
        if tasks_file.exists():
            try:
                with open(tasks_file, 'r') as f:
                    tasks_data = json.load(f)
                    for task_id, data in tasks_data.items():
                        data['status'] = TaskStatus(data['status'])
                        if data.get('current_step'):
                            data['current_step'] = TaskStep(data['current_step'])
                        data['created_at'] = datetime.fromisoformat(data['created_at'])
                        data['updated_at'] = datetime.fromisoformat(data['updated_at'])
                        self.tasks[task_id] = TaskRecord(**data)
            except Exception:
                pass
        
        if devices_file.exists():
            try:
                with open(devices_file, 'r') as f:
                    devices_data = json.load(f)
                    for device_id, data in devices_data.items():
                        data['last_active'] = datetime.fromisoformat(data['last_active'])
                        self.devices[device_id] = DeviceInfo(**data)
            except Exception:
                pass
    
    def _save_data(self):
        tasks_file = self.data_dir / "tasks.json"
        devices_file = self.data_dir / "devices.json"
        
        tasks_data = {
            task_id: {
                'task_id': t.task_id,
                'topic': t.topic,
                'status': t.status.value,
                'progress': t.progress,
                'current_step': t.current_step.value if t.current_step else None,
                'source_device': t.source_device,
                'target_devices': t.target_devices,
                'created_at': t.created_at.isoformat(),
                'updated_at': t.updated_at.isoformat(),
                'results': t.results,
                'error': t.error,
                'pipeline_config': t.pipeline_config
            }
            for task_id, t in self.tasks.items()
        }
        
        devices_data = {
            device_id: {
                'device_id': d.device_id,
                'device_name': d.device_name,
                'device_type': d.device_type,
                'paired_devices': d.paired_devices,
                'is_online': d.is_online,
                'last_active': d.last_active.isoformat()
            }
            for device_id, d in self.devices.items()
        }
        
        with open(tasks_file, 'w') as f:
            json.dump(tasks_data, f, indent=2)
        
        with open(devices_file, 'w') as f:
            json.dump(devices_data, f, indent=2)
    
    async def register_device(
        self,
        device_id: Optional[str] = None,
        device_name: str = "Unknown",
        device_type: str = "desktop"
    ) -> DeviceInfo:
        async with self._lock:
            if not device_id:
                device_id = str(uuid.uuid4())
            
            device = DeviceInfo(
                device_id=device_id,
                device_name=device_name,
                device_type=device_type,
                is_online=True
            )
            self.devices[device_id] = device
            self._save_data()
            
            return device
    
    async def update_device_status(self, device_id: str, is_online: bool):
        async with self._lock:
            if device_id in self.devices:
                self.devices[device_id].is_online = is_online
                self.devices[device_id].last_active = datetime.now()
                self._save_data()
    
    async def pair_devices(self, device_id1: str, device_id2: str) -> bool:
        async with self._lock:
            if device_id1 not in self.devices or device_id2 not in self.devices:
                return False
            
            if device_id2 not in self.devices[device_id1].paired_devices:
                self.devices[device_id1].paired_devices.append(device_id2)
            
            if device_id1 not in self.devices[device_id2].paired_devices:
                self.devices[device_id2].paired_devices.append(device_id1)
            
            self._save_data()
            return True
    
    async def create_task(
        self,
        topic: str,
        source_device: str,
        pipeline_config: Optional[Dict] = None,
        target_devices: Optional[List[str]] = None
    ) -> TaskRecord:
        async with self._lock:
            task_id = str(uuid.uuid4())
            
            task = TaskRecord(
                task_id=task_id,
                topic=topic,
                status=TaskStatus.PENDING,
                source_device=source_device,
                target_devices=target_devices or [],
                pipeline_config=pipeline_config or {}
            )
            
            self.tasks[task_id] = task
            self.task_subscribers[task_id] = []
            self._save_data()
            
            await self._notify_subscribers(task_id, task)
            
            return task
    
    async def update_task_status(
        self,
        task_id: str,
        status: TaskStatus,
        progress: Optional[int] = None,
        current_step: Optional[TaskStep] = None,
        results: Optional[Dict] = None,
        error: Optional[str] = None
    ) -> Optional[TaskRecord]:
        async with self._lock:
            if task_id not in self.tasks:
                return None
            
            task = self.tasks[task_id]
            task.status = status
            task.updated_at = datetime.now()
            
            if progress is not None:
                task.progress = progress
            
            if current_step is not None:
                task.current_step = current_step
            
            if results is not None:
                task.results.update(results)
            
            if error is not None:
                task.error = error
            
            self._save_data()
            await self._notify_subscribers(task_id, task)
            
            return task
    
    async def get_task(self, task_id: str) -> Optional[TaskRecord]:
        async with self._lock:
            return self.tasks.get(task_id)
    
    async def get_tasks_by_device(self, device_id: str) -> List[TaskRecord]:
        async with self._lock:
            device = self.devices.get(device_id)
            if not device:
                return []
            
            all_devices = [device_id] + device.paired_devices
            return [t for t in self.tasks.values() 
                    if t.source_device in all_devices or 
                    any(d in all_devices for d in t.target_devices)]
    
    async def get_pending_tasks(self, device_id: str) -> List[TaskRecord]:
        async with self._lock:
            device = self.devices.get(device_id)
            if not device:
                return []
            
            return [t for t in self.tasks.values()
                    if t.status == TaskStatus.PENDING and
                    (not t.target_devices or device_id in t.target_devices)]
    
    async def subscribe_to_task(self, task_id: str) -> asyncio.Queue:
        async with self._lock:
            if task_id not in self.task_subscribers:
                self.task_subscribers[task_id] = []
            
            queue = asyncio.Queue()
            self.task_subscribers[task_id].append(queue)
            
            if task_id in self.tasks:
                await queue.put(self.tasks[task_id])
            
            return queue
    
    async def unsubscribe_from_task(self, task_id: str, queue: asyncio.Queue):
        async with self._lock:
            if task_id in self.task_subscribers:
                try:
                    self.task_subscribers[task_id].remove(queue)
                except ValueError:
                    pass
    
    async def _notify_subscribers(self, task_id: str, task: TaskRecord):
        if task_id not in self.task_subscribers:
            return
        
        for queue in self.task_subscribers[task_id]:
            try:
                await queue.put(task)
            except asyncio.CancelledError:
                pass
    
    async def get_device(self, device_id: str) -> Optional[DeviceInfo]:
        async with self._lock:
            return self.devices.get(device_id)
    
    async def get_all_devices(self) -> List[DeviceInfo]:
        async with self._lock:
            return list(self.devices.values())
    
    async def cleanup_stale_tasks(self, max_age_hours: int = 72):
        async with self._lock:
            cutoff = datetime.now() - asyncio.timedelta(hours=max_age_hours)
            stale_ids = [
                task_id for task_id, task in self.tasks.items()
                if task.created_at < cutoff
            ]
            
            for task_id in stale_ids:
                del self.tasks[task_id]
                if task_id in self.task_subscribers:
                    del self.task_subscribers[task_id]
            
            self._save_data()
    
    def get_task_summary(self, task_id: str) -> Optional[Dict[str, Any]]:
        task = self.tasks.get(task_id)
        if not task:
            return None
        
        return {
            'task_id': task.task_id,
            'topic': task.topic,
            'status': task.status.value,
            'progress': task.progress,
            'current_step': task.current_step.value if task.current_step else None,
            'created_at': task.created_at.isoformat(),
            'updated_at': task.updated_at.isoformat(),
            'source_device': task.source_device,
            'has_results': len(task.results) > 0
        }