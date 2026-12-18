"""Bounded per-worker throttling. A shared ingress limit is still needed across replicas."""

from collections import OrderedDict
from threading import Lock
from time import monotonic

from fastapi import HTTPException

_windows = OrderedDict()
_lock = Lock()


def throttle(scope, key, maximum, seconds=60):
    identity = (scope, key)
    now = monotonic()
    with _lock:
        start, count = _windows.get(identity, (now, 0))
        if now >= start + seconds:
            start, count = now, 0
        if count >= maximum:
            raise HTTPException(
                429,
                "Too many requests. Please try later.",
                headers={"Retry-After": str(int(start + seconds - now) + 1)},
            )
        _windows[identity] = (start, count + 1)
        _windows.move_to_end(identity)
        if len(_windows) > 10000:
            _windows.popitem(last=False)
