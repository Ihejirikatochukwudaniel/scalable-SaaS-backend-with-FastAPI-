"""Utility functions for the application."""
from datetime import datetime, timezone
from typing import Any, Dict
import json


def to_dict(obj: Any) -> Dict:
    """Convert SQLAlchemy model to dictionary."""
    if hasattr(obj, "__table__"):
        return {c.name: getattr(obj, c.name) for c in obj.__table__.columns}
    return obj.__dict__


def get_current_timestamp() -> datetime:
    """Get current timestamp with UTC timezone."""
    return datetime.now(timezone.utc)


def serialize_json(obj: Any) -> str:
    """Serialize object to JSON."""
    if isinstance(obj, datetime):
        return obj.isoformat()
    return str(obj)


def deserialize_json(data: str) -> Any:
    """Deserialize JSON string."""
    return json.loads(data)
