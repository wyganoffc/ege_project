from pydantic import BaseModel, Field
from typing import Literal

Role = Literal["user", "salesman", "admin"]

class Base(BaseModel):
    pass

class UserSchema(Base):
    """Модель пользователя"""
    id: int = Field(gt=0, description="Номер пользователя")
    name: str = Field(min_length=1, max_length=50, description="Имя пользователя")
    email: str = Field(min_length=10, max_length=150, description="Почта")

class ProductSchema(Base):
    """Модель товара"""
    name: str = Field(min_length=1, max_length=200, description="Название товара")
    salesman: str = Field(min_length=1, max_length=50, description="Продавец")
    price: int = Field(gt=0)
    currency: str = Field(min_length=3, max_length=3)
    count: int = Field(gt=1)

class OrderSchema(Base):
    """Модель заказа"""
    id: int = Field(gt=0, description="Номер заказа")
    salesman: UserSchema
    buyer: UserSchema
    product: ProductSchema
    count: int = Field(gt=0)
    status: str = Field(min_length=1, max_length=50)

class OrderItemSchema(Base):
    """Модель товара по номеру"""
    id: int = Field(gt=0, description="Номер заказа")
    product: ProductSchema

class RefreshSchema(Base):
    refresh_token: str

class AuthSchema(Base):
    login: str = Field(min_length=1, max_length=50, description="Имя пользователя")
    password1: str = Field(min_length=1, max_length=50, description="Пароль")
    password2: str = Field(min_length=1, max_length=50, description="Пароль")
    email: str = Field(min_length=10, max_length=150, description="Почта")
    role: Role

class LoginSchema(Base):
    login: str = Field(min_length=1, max_length=50, description="Имя пользователя")
    password: str = Field(min_length=1, max_length=50, description="Пароль")
