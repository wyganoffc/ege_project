from app.repository.database import engine, async_session
from app.repository.models import Base, Users, Product, Order
from sqlalchemy import select
import uuid, jwt
from app.service.reglog import verify_token
from app.repository.schemas import ProductSchema

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

async def new_user(data: dict) -> bool:
    async with async_session() as session:
        async with session.begin():
            try:
                user = Users(
                    # id = uuid.uuid4(),
                    login = data["login"],
                    password = data["password"],
                    role = data["role"],
                    email = data["email"]
                )
                await session.add(user)
                await session.flush()
                await session.commit()
                return True
            except:
                return False

async def get_user(login: str) -> dict | None:
    async with async_session() as session:
        async with session.begin():
            try:
                stmt = select(Users.password,
                              Users.role,
                              Users.email,
                              Users.id).where(Users.login == login)
                res = await session.execute(stmt)
                data = list(res.scalars().all())
                result = {
                    "login": login,
                    "password": data[0],
                    "role": data[1],
                    "email": data[2],
                    "id": data[3]
                          }
                return result
            except:
                return None

async def get_login(login: str) -> bool:
    async with async_session() as session:
        async with session.begin():
            try:
                stmt = select(Users.login).where(Users.login == login)
                result = await session.execute(stmt)
                user = await result.scalar_one_or_none()
                return False if user is None else True
            except:
                return False

async def get_token(refresh: str):
    async with async_session() as session:
        async with session.begin():
            try:
                data = jwt.decode(refresh)
                if verify_token(data):
                    stmt = select(Users.login).where(Users.id == data.get("sub"))
                    result = await session.execute(stmt)
                    login = result.scalar_one_or_none()
                    ret = get_user(login)
                    return ret
            except:
                return None

async def new_product(product: ProductSchema):
    async with async_session() as session:
        async with session.begin():
            try:
                prod = Product(name=product.name,
                               salesname=product.salesname,
                               price=product.price,
                               currency=product.currency,
                               status="in stock",
                               count=product.count)
                await session.add(prod)
                await session.flush()
                await session.commit()
                return True
            except:
                return False

async def get_productes():
    async with async_session() as session:
        async with session.begin():
            try:
                stmt = select(Product)
                result = await session.execute(stmt)
                productes = await result.scalars().all()
                return productes
            except:
                return None

async def get_product(id):
    async with async_session() as session:
        async with session.begin():
            try:
                stmt = select(Product).where(Product.id == id)
                result = await session.execute(stmt)
                product = await result.one_or_none()
                return product
            except:
                return None

async def create_order(salesman, buyer, product, count):
    async with async_session() as session:
        async with session.begin():
            try:
                order = Order(
                    salesman=salesman,
                    product=product,
                    buyer=buyer,
                    count=count,
                    status="в пути"
                )
                await session.add(order)
                await session.flush()
                await session.commit()
                return True
            except:
                return False