import threading
import time
import uuid
from typing import Any, Dict, Optional

from django.core.cache import cache

_JOB_TTL_SECONDS = 600
_INFLIGHT_TTL_SECONDS = 120
_LOCK = threading.RLock()


def _job_key(job_id: str) -> str:
    return f"ss_validation_job:{job_id}"


def _inflight_key(user_id: int) -> str:
    return f"ss_validation_inflight:{user_id}"


def create_job(user_id: int, idea_name: str) -> str:
    job_id = uuid.uuid4().hex
    now = time.time()
    payload = {
        "job_id": job_id,
        "user_id": int(user_id),
        "idea_name": idea_name,
        "status": "running",  # running | done | error
        "step": 1,
        "percent": 10,
        "message": "Initializing validation parameters...",
        "analysis_id": None,
        "report_url": "",
        "error": "",
        "created_at": now,
        "updated_at": now,
    }
    with _LOCK:
        cache.set(_job_key(job_id), payload, timeout=_JOB_TTL_SECONDS)
        cache.set(_inflight_key(user_id), job_id, timeout=_INFLIGHT_TTL_SECONDS)
    return job_id


def update_job(job_id: str, **fields: Any) -> Optional[Dict[str, Any]]:
    with _LOCK:
        key = _job_key(job_id)
        data = cache.get(key)
        if not isinstance(data, dict):
            return None
        data = dict(data)
        data.update(fields)
        data["updated_at"] = time.time()
        cache.set(key, data, timeout=_JOB_TTL_SECONDS)
        return data


def get_job(job_id: str, user_id: int) -> Optional[Dict[str, Any]]:
    data = cache.get(_job_key(job_id))
    if not isinstance(data, dict):
        return None
    if int(data.get("user_id", -1)) != int(user_id):
        return None
    return data


def get_active_job_for_user(user_id: int) -> Optional[Dict[str, Any]]:
    job_id = cache.get(_inflight_key(user_id))
    if not job_id:
        return None
    job = get_job(job_id, user_id)
    if not job or job.get("status") != "running":
        cache.delete(_inflight_key(user_id))
        return None
    return job


def finish_job(
    job_id: str,
    user_id: int,
    *,
    status: str,
    analysis_id: Optional[int] = None,
    report_url: str = "",
    error: str = "",
    message: str = "",
) -> None:
    updates: Dict[str, Any] = {
        "status": status,
        "analysis_id": analysis_id,
        "report_url": report_url,
        "error": error,
        "message": message or ("Dossier ready!" if status == "done" else error),
    }
    if status == "done":
        updates["step"] = 4
        updates["percent"] = 100
    update_job(job_id, **updates)
    with _LOCK:
        current = cache.get(_inflight_key(user_id))
        if current == job_id:
            cache.delete(_inflight_key(user_id))
