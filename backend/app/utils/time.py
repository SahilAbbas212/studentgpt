from datetime import datetime, timezone


def utc_now():
    """Preserve the existing schema's timezone-naive UTC timestamps."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
