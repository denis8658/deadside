import re
from typing import Any, Dict, List


def parse_log_line(line: str) -> Dict[str, Any]:
    text = (line or "").strip()
    if not text:
        return {"event": "general", "message": ""}

    lower = text.lower()
    if "connected" in lower:
        match = re.search(r"player\s+([a-zA-Z0-9_\-]+)", text, re.IGNORECASE)
        player = match.group(1).strip() if match else text
        return {"event": "join", "player": player, "message": text}

    if "disconnected" in lower or "left" in lower:
        match = re.search(r"player\s+([a-zA-Z0-9_\-]+)", text, re.IGNORECASE)
        player = match.group(1).strip() if match else text
        return {"event": "leave", "player": player, "message": text}

    if "killed" in lower:
        match = re.search(r"player\s+([a-zA-Z0-9_\-]+)", text, re.IGNORECASE)
        by_match = re.search(r"by\s+([a-zA-Z0-9_\-]+)$", text, re.IGNORECASE)
        player = match.group(1).strip() if match else text
        by = by_match.group(1).strip() if by_match else None
        return {"event": "kill", "player": player, "by": by, "message": text}

    if any(token in lower for token in ["error", "failed", "exception", "crash"]):
        return {"event": "error", "message": text}

    return {"event": "general", "message": text}


def parse_log_content(content: str) -> List[Dict[str, Any]]:
    return [parse_log_line(line) for line in content.splitlines() if line.strip()]
