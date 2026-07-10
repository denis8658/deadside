from collections import deque
from typing import Any, Deque, Dict, List


class InMemoryCache:
    def __init__(self) -> None:
        self.files: List[Dict[str, Any]] = []
        self.events: Deque[Dict[str, Any]] = deque(maxlen=500)
        self.raw_logs: Deque[Dict[str, Any]] = deque(maxlen=200)
        self.players_online: Dict[str, Any] = {}
        self.server_status: Dict[str, Any] = {
            "connected": False,
            "last_sync": None,
            "uptime": None,
        }
        self.file_positions: Dict[str, int] = {}
        self.file_contents: Dict[str, str] = {}

    def add_event(self, event: Dict[str, Any]) -> None:
        self.events.append(event)
        self.raw_logs.append(event)

    def get_recent_events(self, limit: int = 50) -> List[Dict[str, Any]]:
        return list(self.events)[-limit:]

    def get_raw_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        return list(self.raw_logs)[-limit:]

    def update_files(self, files: List[Dict[str, Any]]) -> None:
        self.files = files

    def update_players(self, players: Dict[str, Any]) -> None:
        self.players_online = players

    def set_server_status(self, status: Dict[str, Any]) -> None:
        self.server_status.update(status)

    def set_file_position(self, path: str, size: int) -> None:
        self.file_positions[path] = size

    def get_file_position(self, path: str) -> int | None:
        return self.file_positions.get(path)

    def set_file_content(self, path: str, content: str) -> None:
        self.file_contents[path] = content

    def get_file_content(self, path: str) -> str:
        return self.file_contents.get(path, "")
