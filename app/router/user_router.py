from fastapi import APIRouter, Depends, Cookie, HTTPException, status
from app.repository.schemas import RefreshSchema
from fastapi.responses import Response
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.service.reglog import create_acceess_token, verify_token
from app.repository.actions import get_token, get_product, create_order

security = HTTPBearer()
urrouter = APIRouter()

@urrouter.post("/user/create_order/{product_id}", status_code=201)
async def create_order(product_id: int,
                       creds: HTTPAuthorizationCredentials | None = Depends(security),
                       refresh_token: str | None = Cookie(default=None),
                       data: RefreshSchema | None = None
                       ):
    if verify_token(creds):
        if refresh_token:
            user = await get_token(refresh_token)
            product = await get_product(product_id)
            count = product.count
            salesman = product.salesman
            if count > 0:
                await create_order(user=user, salesman=salesman, count=count, product=product)
                return Response(content="ok",
                            status_code=status.HTTP_201_CREATED,
                            headers={"X-App": "fastapi"})
        if data:
            user = await get_token(data)
            product = await get_product(product_id)
            count = product.count
            salesman = product.salesman
            if count > 0:
                await create_order(user=user, salesman=salesman, count=count, product=product)
                return Response(content="ok",
                                status_code=status.HTTP_201_CREATED,
                                headers={"X-App": "fastapi"})
    if verify_token(refresh_token) or verify_token(data):
        access = create_acceess_token()
        if refresh_token:
            user = await get_token(refresh_token)
            product = await get_product(product_id)
            count = product.count
            salesman = product.salesman
            if count > 0:
                await create_order(user=user, salesman=salesman, count=count, product=product)
                return Response(content="ok",
                                status_code=status.HTTP_201_CREATED,
                                headers={"X-App": "fastapi",
                                         "new_access": access})
        if data:
            user = await get_token(data)
            product = await get_product(product_id)
            count = product.count
            salesman = product.salesman
            if count > 0:
                await create_order(user=user, salesman=salesman, count=count, product=product)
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
        detail={"error": "bad_token", "message": "не найден токен"},
        headers={"X-Error-Code": "NO_TOKEN"},
    )