import os
import json
import asyncio
import threading
from typing import Dict, Any, Optional
from fastapi import FastAPI, BackgroundTasks, Request
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from core.orchestrator import IssueSolverOrchestrator

app = FastAPI(title="Agentic Go Issue Solver Dashboard")

# Global orchestration state
current_solver: Optional[IssueSolverOrchestrator] = None
event_queue: Optional[asyncio.Queue] = None
loop: Optional[asyncio.AbstractEventLoop] = None

@app.on_event("startup")
async def startup_event():
    global event_queue, loop
    loop = asyncio.get_running_loop()
    event_queue = asyncio.Queue()

class SolverRequest(BaseModel):
    repo_path: str
    issue_title: str
    issue_desc: str
    provider: str = "mock"
    model: Optional[str] = None
    api_key: Optional[str] = None

# Custom event listener callback
def sse_callback(agent: str, event_type: str, message: str):
    global loop, event_queue
    if loop and event_queue:
        # Schedule the coroutine onto the running event loop
        asyncio.run_coroutine_threadsafe(
            event_queue.put({
                "agent": agent,
                "type": event_type,
                "message": message,
                "timestamp": time_format()
            }),
            loop
        )

def time_format():
    import time
    return time.strftime("%H:%M:%S")

def run_solver_sync(repo_path: str, title: str, desc: str, provider: str, model: Optional[str], api_key: Optional[str]):
    global current_solver
    current_solver = IssueSolverOrchestrator(
        repo_path=repo_path,
        issue_title=title,
        issue_desc=desc,
        provider=provider,
        model=model,
        api_key=api_key
    )
    current_solver.register_listener(sse_callback)
    current_solver.run()

@app.post("/api/run")
async def run_solver(req: SolverRequest, background_tasks: BackgroundTasks):
    global loop
    if not loop:
        loop = asyncio.get_running_loop()
    background_tasks.add_task(
        run_solver_sync,
        req.repo_path,
        req.issue_title,
        req.issue_desc,
        req.provider,
        req.model,
        req.api_key
    )
    return {"status": "started", "message": "Solver execution started in background."}

@app.get("/api/status")
def get_status():
    global current_solver
    if not current_solver:
        return {"status": "idle"}
    return current_solver.state

@app.get("/api/events")
async def events_endpoint(request: Request):
    async def event_generator():
        while True:
            # Check client disconnect
            if await request.is_disconnected():
                break
            
            # Fetch new log from queue
            try:
                if not event_queue:
                    await asyncio.sleep(0.2)
                    continue
                event = await asyncio.wait_for(event_queue.get(), timeout=1.0)
                yield f"data: {json.dumps(event)}\n\n"
            except asyncio.TimeoutError:
                yield "data: {\"type\": \"heartbeat\"}\n\n"
                
    return StreamingResponse(event_generator(), media_type="text/event-stream")

# Mount Static assets
static_path = os.path.join(os.path.dirname(__file__), "static")
if not os.path.exists(static_path):
    os.makedirs(static_path)

app.mount("/", StaticFiles(directory=static_path, html=True), name="static")
