import hmac
from fastapi import Header, HTTPException
from app.config import APP_API_KEY

def verify_app_key(x_api_key: str | None = Header(default=None)) -> None:
    if APP_API_KEY and not hmac.compare_digest(x_api_key or "", APP_API_KEY):
        raise HTTPException(status_code=401, detail="Invalid or missing app API key.")
