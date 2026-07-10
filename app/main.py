import asyncio
import os
from contextlib import asynccontextmanager
from typing import Any, Dict, List

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.services.cache import InMemoryCache
from app.services.ftp_client import DeadsideFTPClient
from app.services.log_parser import parse_log_content


FTP_HOST = os.getenv("DEADSIDE_FTP_HOST", "78.111.102.16")
FTP_PORT = int(os.getenv("DEADSIDE_FTP_PORT", "28221"))
FTP_USER = os.getenv("DEADSIDE_FTP_USER", "gpftp12095803634110530")
FTP_PASSWORD = os.getenv("DEADSIDE_FTP_PASSWORD", "hRaQi8c2")
CORS_ALLOW_ORIGINS = os.getenv("DEADSIDE_CORS_ALLOW_ORIGINS", "*").split(",")

cache = InMemoryCache()
ftp_client = DeadsideFTPClient(FTP_HOST, FTP_PORT, FTP_USER, FTP_PASSWORD)


class RconCommandRequest(BaseModel):
    command: str
    password: str


class FileEditRequest(BaseModel):
    path: str
    content: str


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: Dict[str, Any]) -> None:
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception:
                self.disconnect(connection)


manager = ConnectionManager()


async def sync_worker() -> None:
    while True:
        try:
            ftp_client.connect()
            files = ftp_client.walk_tree("/", extensions={".log", ".cfg", ".json", ".txt"}, max_depth=4)
            cache.update_files(files)

            log_files = [item for item in files if item["name"].endswith(".log") or "/Logs/" in item["path"]]
            for file_item in log_files:
                path = file_item["path"]
                previous_size = cache.get_file_position(path)
                try:
                    size = ftp_client.get_file_size(path)
                except Exception:
                    continue

                if previous_size is None or size != previous_size:
                    offset = previous_size or 0
                    if size < (previous_size or 0):
                        offset = 0
                    content = ftp_client.read_file_chunk(path, offset=offset)
                    if content:
                        existing_content = cache.get_file_content(path)
                        merged_content = existing_content + content
                        cache.set_file_content(path, merged_content)
                        events = parse_log_content(content)
                        for event in events:
                            if event.get("event") != "general" or event.get("message"):
                                cache.add_event(event)
                                if event.get("event") == "join":
                                    cache.players_online[event["player"]] = {"name": event["player"], "status": "online"}
                                elif event.get("event") == "leave":
                                    cache.players_online.pop(event["player"], None)
                                await manager.broadcast({"type": "log", "data": event})
                        cache.update_players(cache.players_online)

                cache.set_file_position(path, size)

            cache.set_server_status({
                "connected": True,
                "last_sync": "just now",
                "uptime": "unknown",
            })
            await manager.broadcast({"type": "status", "data": cache.server_status})
        except Exception as exc:
            cache.set_server_status({"connected": False, "last_sync": str(exc)})
            await manager.broadcast({"type": "status", "data": cache.server_status})
        await asyncio.sleep(5)


@asynccontextmanager
async def lifespan(app: FastAPI):
    task = asyncio.create_task(sync_worker())
    try:
        yield
    finally:
        task.cancel()
        ftp_client.close()


app = FastAPI(title="Deadside Monitoring API", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ALLOW_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/server/info")
async def server_info() -> Dict[str, Any]:
    return {"server": "deadside", "status": cache.server_status}


@app.get("/server/config")
async def server_config() -> Dict[str, Any]:
    return {"config": {"ftp_host": FTP_HOST, "ftp_port": FTP_PORT}}


@app.get("/players/online")
async def players_online() -> Dict[str, Any]:
    return {"online": cache.players_online}


@app.get("/players/history")
async def players_history() -> Dict[str, Any]:
    return {"history": cache.get_recent_events(limit=100)}


@app.get("/logs/recent")
async def logs_recent() -> Dict[str, Any]:
    return {"events": cache.get_recent_events(limit=50)}


@app.get("/logs/raw")
async def logs_raw() -> Dict[str, Any]:
    return {"raw": cache.get_raw_logs(limit=50)}


@app.get("/world/state")
async def world_state() -> Dict[str, Any]:
    return {"world": {"status": "ok"}}


@app.get("/files")
async def files() -> Dict[str, Any]:
    return {"files": cache.files}


@app.get("/files/content")
async def file_content(path: str) -> Dict[str, Any]:
    return {"path": path, "content": cache.get_file_content(path)}


@app.post("/files/upload")
async def upload_file() -> Dict[str, Any]:
    raise HTTPException(status_code=501, detail="Not implemented")


@app.post("/files/edit")
async def edit_file(payload: FileEditRequest) -> Dict[str, Any]:
    cache.set_file_content(payload.path, payload.content)
    return {"path": payload.path, "message": "content updated"}


@app.post("/rcon/command")
async def rcon_command(payload: RconCommandRequest) -> Dict[str, Any]:
    if not payload.password:
        raise HTTPException(status_code=400, detail="RCON password is required")
    return {"command": payload.command, "status": "queued"}


@app.post("/server/restart")
async def server_restart() -> Dict[str, Any]:
    return {"status": "restart requested"}


@app.websocket("/ws/live")
async def live_websocket(websocket: WebSocket) -> None:
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
