from app.services.log_parser import parse_log_line
from app.services.cache import InMemoryCache


def test_parse_join_event():
    payload = parse_log_line("Player John connected")
    assert payload["event"] == "join"
    assert payload["player"] == "John"


def test_parse_kill_event():
    payload = parse_log_line("Player Mike killed by Zombie")
    assert payload["event"] == "kill"
    assert payload["player"] == "Mike"
    assert payload["by"] == "Zombie"


def test_cache_tracks_recent_events():
    cache = InMemoryCache()
    cache.add_event({"event": "join", "player": "John"})
    cache.add_event({"event": "leave", "player": "John"})
    assert len(cache.get_recent_events(limit=10)) == 2
