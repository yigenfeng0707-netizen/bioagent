"""
REST API for Multi-Device Task Synchronization
"""

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import asyncio
import json

from .task_sync import TaskSyncManager, TaskStatus, TaskStep

app = FastAPI(title="BioAgent Sync API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

sync_manager = TaskSyncManager()


class DeviceRegistration(BaseModel):
    device_id: Optional[str] = None
    device_name: str = "Unknown"
    device_type: str = "desktop"


class DevicePairing(BaseModel):
    target_device_id: str


class TaskCreate(BaseModel):
    topic: str = Field(..., description="Research topic")
    pipeline_config: Optional[Dict[str, Any]] = None
    source_device: str = Field(..., description="Device ID that created the task")
    target_devices: Optional[List[str]] = None


class TaskUpdate(BaseModel):
    status: Optional[str] = None
    progress: Optional[int] = None
    current_step: Optional[str] = None
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None


class TaskSummary(BaseModel):
    task_id: str
    topic: str
    status: str
    progress: int
    current_step: Optional[str]
    created_at: str
    updated_at: str
    source_device: str
    has_results: bool


class DeviceSummary(BaseModel):
    device_id: str
    device_name: str
    device_type: str
    is_online: bool
    paired_devices: List[str]


@app.post("/api/v1/devices/register", response_model=DeviceSummary)
async def register_device(device: DeviceRegistration):
    device_info = await sync_manager.register_device(
        device_id=device.device_id,
        device_name=device.device_name,
        device_type=device.device_type
    )
    return DeviceSummary(
        device_id=device_info.device_id,
        device_name=device_info.device_name,
        device_type=device_info.device_type,
        is_online=device_info.is_online,
        paired_devices=device_info.paired_devices
    )


@app.get("/api/v1/devices/{device_id}", response_model=DeviceSummary)
async def get_device(device_id: str):
    device = await sync_manager.get_device(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return DeviceSummary(
        device_id=device.device_id,
        device_name=device.device_name,
        device_type=device.device_type,
        is_online=device.is_online,
        paired_devices=device.paired_devices
    )


@app.get("/api/v1/devices", response_model=List[DeviceSummary])
async def get_all_devices():
    devices = await sync_manager.get_all_devices()
    return [DeviceSummary(
        device_id=d.device_id,
        device_name=d.device_name,
        device_type=d.device_type,
        is_online=d.is_online,
        paired_devices=d.paired_devices
    ) for d in devices]


@app.post("/api/v1/devices/{device_id}/pair")
async def pair_devices(device_id: str, pairing: DevicePairing):
    success = await sync_manager.pair_devices(device_id, pairing.target_device_id)
    if not success:
        raise HTTPException(status_code=400, detail="Failed to pair devices")
    return {"success": True, "message": "Devices paired successfully"}


@app.post("/api/v1/tasks", response_model=TaskSummary)
async def create_task(task: TaskCreate):
    task_record = await sync_manager.create_task(
        topic=task.topic,
        source_device=task.source_device,
        pipeline_config=task.pipeline_config,
        target_devices=task.target_devices
    )
    return TaskSummary(
        task_id=task_record.task_id,
        topic=task_record.topic,
        status=task_record.status.value,
        progress=task_record.progress,
        current_step=task_record.current_step.value if task_record.current_step else None,
        created_at=task_record.created_at.isoformat(),
        updated_at=task_record.updated_at.isoformat(),
        source_device=task_record.source_device,
        has_results=len(task_record.results) > 0
    )


@app.get("/api/v1/tasks/{task_id}", response_model=TaskSummary)
async def get_task(task_id: str):
    task = await sync_manager.get_task(task_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    return TaskSummary(
        task_id=task.task_id,
        topic=task.topic,
        status=task.status.value,
        progress=task.progress,
        current_step=task.current_step.value if task.current_step else None,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
        source_device=task.source_device,
        has_results=len(task.results) > 0
    )


@app.get("/api/v1/tasks", response_model=List[TaskSummary])
async def get_tasks(device_id: Optional[str] = None):
    if device_id:
        tasks = await sync_manager.get_tasks_by_device(device_id)
    else:
        tasks = [t for t in sync_manager.tasks.values()]
    return [TaskSummary(
        task_id=t.task_id,
        topic=t.topic,
        status=t.status.value,
        progress=t.progress,
        current_step=t.current_step.value if t.current_step else None,
        created_at=t.created_at.isoformat(),
        updated_at=t.updated_at.isoformat(),
        source_device=t.source_device,
        has_results=len(t.results) > 0
    ) for t in tasks]


@app.get("/api/v1/tasks/{device_id}/pending", response_model=List[TaskSummary])
async def get_pending_tasks(device_id: str):
    tasks = await sync_manager.get_pending_tasks(device_id)
    return [TaskSummary(
        task_id=t.task_id,
        topic=t.topic,
        status=t.status.value,
        progress=t.progress,
        current_step=t.current_step.value if t.current_step else None,
        created_at=t.created_at.isoformat(),
        updated_at=t.updated_at.isoformat(),
        source_device=t.source_device,
        has_results=len(t.results) > 0
    ) for t in tasks]


@app.put("/api/v1/tasks/{task_id}", response_model=TaskSummary)
async def update_task(task_id: str, update: TaskUpdate):
    status = None
    if update.status:
        try:
            status = TaskStatus(update.status)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status value")
    
    current_step = None
    if update.current_step:
        try:
            current_step = TaskStep(update.current_step)
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid current_step value")
    
    task = await sync_manager.update_task_status(
        task_id=task_id,
        status=status if status else TaskStatus.PENDING,
        progress=update.progress,
        current_step=current_step,
        results=update.results,
        error=update.error
    )
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return TaskSummary(
        task_id=task.task_id,
        topic=task.topic,
        status=task.status.value,
        progress=task.progress,
        current_step=task.current_step.value if task.current_step else None,
        created_at=task.created_at.isoformat(),
        updated_at=task.updated_at.isoformat(),
        source_device=task.source_device,
        has_results=len(task.results) > 0
    )


class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)


connection_manager = ConnectionManager()


@app.websocket("/ws/v1/tasks")
async def websocket_endpoint(websocket: WebSocket):
    await connection_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
            if data.get('action') == 'subscribe':
                task_id = data.get('task_id')
                if task_id:
                    queue = await sync_manager.subscribe_to_task(task_id)
                    try:
                        while True:
                            task = await queue.get()
                            await websocket.send_json({
                                'type': 'task_update',
                                'task_id': task.task_id,
                                'status': task.status.value,
                                'progress': task.progress,
                                'current_step': task.current_step.value if task.current_step else None,
                                'timestamp': datetime.now().isoformat()
                            })
                    finally:
                        await sync_manager.unsubscribe_from_task(task_id, queue)
    except WebSocketDisconnect:
        connection_manager.disconnect(websocket)


@app.get("/api/v1/health")
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)