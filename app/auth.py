from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
import httpx

from .config import get_settings

_bearer = HTTPBearer(auto_error=False)


async def require_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> dict:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Bearer token required")
    settings = get_settings()
    base = settings.django_api_base_url.rstrip("/")
    url = f"{base}/api/accounts/me/"
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            res = await client.get(
                url,
                headers={"Authorization": f"Bearer {credentials.credentials}"},
            )
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Could not verify token with CMS API") from None
    if res.status_code != 200:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    return res.json()