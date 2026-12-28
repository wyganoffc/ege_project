from fastapi import HTTPException, status
from fastapi.responses import Response
from app.repository.schemas import AuthSchema
from app.service.reglog import create_hash
from app.repository.actions import get_login, new_user

async def register(data: AuthSchema):
    if await get_login(data.login):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail={"error": "using_login", "message": "Логин занят"},
            headers={"X-Error-Code": "USING_LOGIN"},
        )
    if data.role == "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"error": "forbiden", "message": "дождитесь ручного внесения от другого администратора"},
            headers={"X-Error-Code": "FORBIDEN"},
        )
    if data.password1 != data.password2:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={"error": "incorrect_password", "message": "Пароли не совпадают"},
            headers={"X-Error-Code": "INCORRECT_PASSWORD"},
        )

    hash_password = await create_hash(data.password1)

    datafdb = {
        "login": data.login,
        "password": hash_password,
        "role": data.role,
        "email": data.email
    }

    result = await new_user(datafdb)
    if result:
        return Response(
            content="Создан пользователь",
            status_code=status.HTTP_201_CREATED,
            headers={"X-Custom": "create_user"},
        )
    raise HTTPException(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        detail={"error": "server_error", "message": "Ошибка на стороне сервера"},
        headers={"X-Error-Code": "SERVER_ERROR"},
    )