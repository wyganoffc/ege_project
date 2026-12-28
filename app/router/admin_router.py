from fastapi import APIRouter, Depends, Cookie, HTTPException, status
from app.repository.schemas import ProductSchema, RefreshSchema
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.service.reglog import create_acceess_token, create_refresh_token, verify_token, require_role
from app.repository.actions import get_token, new_product, get_productes
from app.service.reglog import require_role

adrouter = APIRouter()
security = HTTPBearer()

@adrouter.get("/admin/get_all_product", status_code=200)
async def get_productes(creds: HTTPAuthorizationCredentials | None = Depends(security),
                        refresh_token: str | None = Cookie(default=None),
                        data: RefreshSchema | None = None):
    if verify_token(creds):
        if refresh_token:
            dat = await get_token(refresh_token)
            if await require_role("admin", refresh=refresh_token, login=dat["login"]):
                return await get_productes()
        if data:
            dat = await get_token(refresh_token)
            if await require_role("admin", refresh=refresh_token, login=dat["login"]):
                return await get_productes()
    if verify_token(refresh_token) or verify_token(data):
        access = create_acceess_token()
        if refresh_token:
            dat = await get_token(refresh_token)
            if await require_role("admin", refresh=refresh_token, login=dat["login"]):
                return {"new_access": access, "result": get_productes()}
        if data:
            dat = await get_token(refresh_token)
            if await require_role("admin", refresh=refresh_token, login=dat["login"]):
                return {"new_access": access, "result": get_productes()}

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "server_error", "message": "Ошибка на стороне сервера"},
            headers={"X-Error-Code": "SERVER_ERROR"},
        )
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"error": "bad_token", "message": "Токен нерабочий"},
        headers={"X-Error-Code": "BAD_TOKEN"},
    )