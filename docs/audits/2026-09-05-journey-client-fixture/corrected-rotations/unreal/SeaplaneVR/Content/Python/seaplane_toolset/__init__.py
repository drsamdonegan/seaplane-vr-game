"""Project tool state survives the standard Python module reload mechanism."""
import uuid

if "_STATE" not in globals():
    _STATE = {"session_id": uuid.uuid4().hex, "cleanup_started": False, "busy": False}
