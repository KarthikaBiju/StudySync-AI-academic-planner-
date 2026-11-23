from datetime import datetime, timezone


def utcnow():
    """Naive UTC timestamp (MySQL DATETIME has no tz). All stored times are UTC."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
