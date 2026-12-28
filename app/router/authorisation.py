from fastapi import APIRouter, Depends, Cookie, HTTPException, status
from fastapi.responses import Response
from app.repository.schemas import LoginSchema, AuthSchema, RefreshSchema
from app.service.register import register
from app.service.login import login
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.service.reglog import create_acceess_token, create_refresh_token, verify_token
from app.repository.actions import get_token

security = HTTPBearer()
aurouter = APIRouter()

@aurouter.post("/auth/register", status_code=201)
async def post_register(data: AuthSchema):
    await register(data)
    access = create_acceess_token()
    refresh = create_refresh_token()
    Response.set_cookie(key="refresh_token", value=refresh, httponly=True)
    return Response(content="ok",
                    status_code=status.HTTP_201_CREATED,
                    headers={"X-App": "fastapi",
                             "access": access,
                             "refresh": refresh})

@aurouter.get("/auth/login", status_code=200)
async def get_login(creds: HTTPAuthorizationCredentials | None = Depends(security), refresh_token: str | None = Cookie(default=None), data: RefreshSchema | None = None):
    if verify_token(creds):
        if refresh_token:
            dat = await get_token(refresh_token)
            user = LoginSchema(
                login = dat.get("login"),
                password = dat.get("password")
            )
            await login(user)
            return Response(content="ok",
                            status_code=status.HTTP_201_CREATED,
                            headers={"X-App": "fastapi"})
        if data:
            dat = await get_token(data.refresh_token)
            user = LoginSchema(
                login=dat.get("login"),
                password=dat.get("password")
            )
            await login(user)
            return Response(content="ok",
                            status_code=status.HTTP_201_CREATED,
                            headers={"X-App": "fastapi"})
    if verify_token(refresh_token) or verify_token(data):
        access = create_acceess_token()
        if refresh_token:
            dat = await get_token(refresh_token)
            user = LoginSchema(
                login=dat.get("login"),
                password=dat.get("password")
            )
            await login(user)
            return Response(content="ok",
                        status_code=status.HTTP_201_CREATED,
                        headers={"X-App": "fastapi",
                                 "access": access})
        if data:
            dat = await get_token(data.refresh_token)
            user = LoginSchema(
                login=dat.get("login"),
                password=dat.get("password")
            )
            await login(user)
            return Response(content="ok",
                            status_code=status.HTTP_201_CREATED,
                            headers={"X-App": "fastapi",
                                     "access": access})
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

@aurouter.post("/refresh", status_code=201)
async def post_refresh(creds: HTTPAuthorizationCredentials = Depends(security)):
    try:
        if verify_token(creds):
            refresh = create_refresh_token()
            Response.set_cookie(key="refresh_token", value=refresh, httponly=True)
            return {"status_code": 201, "description": "рефреш обновлён"}
        access = create_acceess_token()
        refresh = create_refresh_token()
        Response.set_cookie(key="refresh_token", value=refresh, httponly=True)
        return Response(content="ok",
                        status_code=status.HTTP_201_CREATED,
                        headers={"X-App": "fastapi",
                                 "access": access,
                                 "refresh": refresh})
    except:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={"error": "server_error", "message": "Ошибка на стороне сервера"},
            headers={"X-Error-Code": "SERVER_ERROR"},
        )