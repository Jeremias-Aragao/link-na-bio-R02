import hashlib
import os
from typing import Dict
from flask import Request

def hash_ip(request: Request) -> str:
    salt = os.getenv("IP_HASH_SALT", "change-me").encode("utf-8")
    ip = (
        request.headers.get("CF-Connecting-IP")
        or request.headers.get("X-Forwarded-For", "").split(",")[0].strip()
        or request.remote_addr
        or "0.0.0.0"
    ).encode("utf-8")
    return hashlib.sha256(salt + b"|" + ip).hexdigest()

def extract_utms(request: Request) -> Dict[str, str]:
    def g(key: str):
        v = (request.args.get(key) or "").strip()
        return v if v else None
    return {
        "utm_source": g("utm_source"),
        "utm_medium": g("utm_medium"),
        "utm_campaign": g("utm_campaign"),
        "utm_content": g("utm_content"),
        "utm_term": g("utm_term"),
    }
