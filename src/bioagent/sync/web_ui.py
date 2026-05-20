"""
Mobile-friendly Web UI for BioAgent Task Management
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import asyncio
import json

from .task_sync import TaskSyncManager, TaskStatus, TaskStep

app = FastAPI(title="BioAgent Mobile Web", version="1.0")

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))
sync_manager = TaskSyncManager()

@app.get("/")
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/tasks")
async def get_tasks_for_web(device_id: str = "default"):
    tasks = await sync_manager.get_tasks_by_device(device_id)
    return [{
        'task_id': t.task_id,
        'topic': t.topic,
        'status': t.status.value,
        'progress': t.progress,
        'current_step': t.current_step.value if t.current_step else None,
        'created_at': t.created_at.isoformat(),
        'source_device': t.source_device
    } for t in tasks]


@app.post("/tasks")
async def create_task_for_web(topic: str, device_id: str = "default"):
    task = await sync_manager.create_task(
        topic=topic,
        source_device=device_id
    )
    return {
        'task_id': task.task_id,
        'topic': task.topic,
        'status': task.status.value
    }


@app.get("/devices")
async def get_devices_for_web():
    devices = await sync_manager.get_all_devices()
    return [{
        'device_id': d.device_id,
        'device_name': d.device_name,
        'device_type': d.device_type,
        'is_online': d.is_online,
        'paired_devices': d.paired_devices
    } for d in devices]


@app.post("/devices/register")
async def register_device_for_web(device_name: str = "Web Client", device_type: str = "web"):
    device = await sync_manager.register_device(
        device_name=device_name,
        device_type=device_type
    )
    return {
        'device_id': device.device_id,
        'device_name': device.device_name,
        'device_type': device.device_type
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)