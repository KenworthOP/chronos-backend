import os

from fastapi import Header, HTTPException


ADMIN_USERNAME = os.getenv("CHRONOS_ADMIN_USERNAME")
ADMIN_PASSWORD = os.getenv("CHRONOS_ADMIN_PASSWORD")


def verify_admin(
    username: str = Header(None),
    password: str = Header(None)
):
    if not ADMIN_USERNAME or not ADMIN_PASSWORD:
        raise HTTPException(
            status_code=500,
            detail="Admin credentials not configured"
        )

    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        raise HTTPException(
            status_code=401,
            detail="Admin access required"
        )

    return None