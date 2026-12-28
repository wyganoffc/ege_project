import uuid
from sqlalchemy import String, Text, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass

class Users(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    login: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    password: Mapped[str] = mapped_column(Text, nullable=False)
    role: Mapped[str] = mapped_column(String(50), nullable=False)
    email: Mapped[str] = mapped_column(String(150), nullable=False)

class Product(Base):
    __tablename__ = "productes"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    salesman: Mapped[Users]
    price: Mapped[int] = mapped_column(CheckConstraint("price > 0"), nulladble=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)
    count: Mapped[int] = mapped_column(CheckConstraint("count >= 0"), nullable=False)

class Order(Base):
    __tablename__ = "orders"
    id: Mapped[int] = mapped_column(primary_key=True, nullable=False)
    salesman: Mapped[Users]
    product: Mapped[Product]
    buyer: Mapped[Users]
    count: Mapped[int] = mapped_column(CheckConstraint("count >= 0"), nullable=False)
    status: Mapped[str] = mapped_column(String(50), nullable=False)