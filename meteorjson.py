"""Standard-library JSON compatibility for LangGraph SDK imports."""

import json

JSONDecodeError = json.JSONDecodeError


def dumps(value, *args, **kwargs):
    return json.dumps(value, *args, **kwargs).encode("utf-8")


def loads(value, *args, **kwargs):
    if isinstance(value, (bytes, bytearray, memoryview)):
        value = bytes(value).decode("utf-8")
    return json.loads(value, *args, **kwargs)
