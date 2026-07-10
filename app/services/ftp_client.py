import os
from ftplib import FTP, error_perm
from typing import Any, Dict, List


class DeadsideFTPClient:
    def __init__(self, host: str, port: int, username: str, password: str) -> None:
        self.host = host
        self.port = port
        self.username = username
        self.password = password
        self._ftp: FTP | None = None

    def connect(self) -> FTP:
        if self._ftp is not None:
            return self._ftp

        ftp = FTP()
        ftp.connect(self.host, self.port, timeout=10)
        ftp.login(self.username, self.password)
        ftp.set_pasv(True)
        self._ftp = ftp
        return ftp

    def list_tree(self, path: str = ".") -> List[Dict[str, Any]]:
        ftp = self._ftp or self.connect()
        current_dir = ftp.pwd()
        items: List[Dict[str, Any]] = []
        try:
            ftp.cwd(path)
            entries = ftp.mlsd()
            for name, facts in entries:
                if name in (".", ".."):
                    continue
                item_path = os.path.join(path, name).replace("\\", "/")
                items.append({
                    "name": name,
                    "type": facts.get("type", "file"),
                    "path": item_path if item_path.startswith("/") else f"/{item_path.lstrip('/')}",
                })
        except error_perm:
            return []
        finally:
            ftp.cwd(current_dir)

        return items

    def walk_tree(self, path: str = "/", extensions: set[str] | None = None, max_depth: int = 5) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []

        def recurse(current_path: str, depth: int) -> None:
            if depth < 0:
                return
            for item in self.list_tree(current_path):
                if item["type"] == "dir":
                    recurse(item["path"], depth - 1)
                else:
                    if not extensions or os.path.splitext(item["name"])[1].lower() in extensions:
                        results.append(item)

        recurse(path, max_depth)
        return results

    def read_file(self, path: str) -> str:
        ftp = self._ftp or self.connect()
        chunks: List[str] = []

        def callback(block: bytes) -> None:
            chunks.append(block.decode("utf-8", errors="replace"))

        ftp.retrbinary(f"RETR {path}", callback=callback)
        return "".join(chunks)

    def read_file_chunk(self, path: str, offset: int = 0) -> str:
        ftp = self._ftp or self.connect()
        chunks: List[str] = []

        def callback(block: bytes) -> None:
            chunks.append(block.decode("utf-8", errors="replace"))

        ftp.retrbinary(f"RETR {path}", callback=callback, rest=offset)
        return "".join(chunks)

    def get_file_size(self, path: str) -> int:
        ftp = self._ftp or self.connect()
        return int(ftp.size(path))

    def close(self) -> None:
        if self._ftp is not None:
            self._ftp.quit()
            self._ftp = None
