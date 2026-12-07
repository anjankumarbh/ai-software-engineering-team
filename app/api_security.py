import secrets

from fastapi import HTTPException, Security
from fastapi.security import APIKeyHeader

from app.api_config import BACKEND_API_KEY


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def require_api_key(
    api_key: str | None = Security(api_key_header)
):

    if not BACKEND_API_KEY:

        raise HTTPException(
            status_code=503,
            detail="Backend authentication is not configured."
        )

    if (
        api_key is None
        or not secrets.compare_digest(
            api_key.encode("utf-8"),
            BACKEND_API_KEY.encode("utf-8")
        )
    ):

        raise HTTPException(
            status_code=401,
            detail="Missing or invalid API key."
        )

    return api_key