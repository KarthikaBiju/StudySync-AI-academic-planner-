"""Tiny declarative validator: a spec maps field -> (validator, required)."""
import re
from datetime import datetime, time

from utils.errors import ApiError

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def v_str(min_len=1, max_len=255):
    def f(v):
        if not isinstance(v, str):
            raise ValueError("must be a string")
        v = v.strip()
        if not min_len <= len(v) <= max_len:
            raise ValueError(f"length must be {min_len}-{max_len}")
        return v
    return f


def v_int(lo, hi):
    def f(v):
        if isinstance(v, bool) or not isinstance(v, int):
            raise ValueError("must be an integer")
        if not lo <= v <= hi:
            raise ValueError(f"must be between {lo} and {hi}")
        return v
    return f


def v_float(lo, hi):
    def f(v):
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            raise ValueError("must be a number")
        if not lo <= v <= hi:
            raise ValueError(f"must be between {lo} and {hi}")
        return float(v)
    return f


def v_bool(v):
    if not isinstance(v, bool):
        raise ValueError("must be true or false")
    return v


def v_choice(*options):
    def f(v):
        if v not in options:
            raise ValueError("must be one of: " + ", ".join(options))
        return v
    return f


def v_time(v):
    try:
        return datetime.strptime(v, "%H:%M").time()
    except (TypeError, ValueError):
        raise ValueError("must be HH:MM")


def v_date(v):
    if isinstance(v, datetime):
        return v.date()
    try:
        return datetime.strptime(str(v).split("T")[0], "%Y-%m-%d").date()
    except (TypeError, ValueError):
        raise ValueError("must be YYYY-MM-DD")


def v_datetime(v):
    if isinstance(v, datetime):
        return v
    if not isinstance(v, str):
        raise ValueError("must be an ISO datetime string")
    v = v.replace("Z", "+00:00")
    for fmt in ("%Y-%m-%dT%H:%M:%S", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d"):
        try:
            return datetime.strptime(v[:19], fmt)
        except ValueError:
            pass
    try:
        return datetime.fromisoformat(v).replace(tzinfo=None)
    except Exception:
        raise ValueError("must be a valid ISO datetime (e.g. YYYY-MM-DDTHH:MM:SS)")


def v_email(v):
    v = v_str(3, 254)(v).lower()
    if not EMAIL_RE.match(v):
        raise ValueError("invalid email address")
    return v


def v_password(v):
    if not isinstance(v, str) or not 8 <= len(v) <= 128:
        raise ValueError("must be 8-128 characters")
    if not (re.search(r"[A-Za-z]", v) and re.search(r"\d", v)):
        raise ValueError("must contain a letter and a digit")
    return v


def v_optional(fn):
    return lambda v: None if v is None else fn(v)


def parse(data, spec, partial=False):
    """Validate `data` against `spec`. Raises ApiError(422) listing every bad field."""
    if not isinstance(data, dict):
        raise ApiError("A JSON object is required", 400)
    out, errors = {}, {}
    for name, (fn, required) in spec.items():
        if name not in data:
            if required and not partial:
                errors[name] = "required"
            continue
        try:
            out[name] = fn(data[name])
        except ValueError as e:
            errors[name] = str(e)
    if errors:
        raise ApiError("Validation failed", 422, errors)
    return out


def hhmm(t):
    return t.strftime("%H:%M") if isinstance(t, time) else None
