from fastapi import APIRouter, Depends, Cookie, HTTPException, status
from app.repository.schemas import ProductSchema, RefreshSchema
from fastapi.responses import Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.service.reglog import create_acceess_token, create_refresh_token, verify_token, require_role
from app.repository.actions import get_token, new_product

security = HTTPBearer()
cprouter = APIRouter()

@cprouter.post("/salesman/create_product", status_code=201)
async def create_product(product: ProductSchema,
                         creds: HTTPAuthorizationCredentials | None = Depends(security),
                         refresh_token: str | None = Cookie(default=None),
                         data: RefreshSchema | None = None):
    if verify_token(creds):
        if refresh_token:
            salesman = await get_token(refresh_token)
            if await require_role("salesman", login=salesman.get("login")):
                await new_product(product)
                return Response(content="ok",
                            status_code=status.HTTP_201_CREATED,
                            headers={"X-App": "fastapi"})
        if data:
            salesman = await get_token(data.refresh_token)
            if await require_role("salesman", login=salesman.get("login")):
                await new_product(product)
                return Response(content="ok",
                            status_code=status.HTTP_201_CREATED,
                            headers={"X-App": "fastapi"})
    if verify_token(refresh_token) or verify_token(data):
        access = create_acceess_token()
        if refresh_token:
            salesman = await get_token(refresh_token)
            if await require_role("salesman", login=salesman.get("login")):
                await new_product(product)
                return Response(content="ok",
                                status_code=status.HTTP_201_CREATED,
                                headers={"X-App": "fastapi",
                                         "new_access": access})
        if data:
            salesman = await get_token(data.refresh_token)
            if await require_role("salesman", login=salesman.get("login")):
                await new_product(product)
                return Response(content="ok",
                                status_code=status.HTTP_201_CREATED,
                                headers={"X-App": "fastapi",
                                         "new_access": access})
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