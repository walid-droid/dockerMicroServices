import os
from sqlalchemy import create_engine, select, String, Integer , delete, update
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///catalogue.db")
engine = create_engine(DATABASE_URL)


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    price: Mapped[int]
    stock: Mapped[int] = mapped_column(default=0)

    def to_dict(self):
        return {"id": self.id, "name": self.name,
                "price": self.price, "stock": self.stock}


def init_db():
    Base.metadata.create_all(engine)

def get_products():
    with Session(engine) as session:
        products = session.scalars(select(Product)).all()
        return [p.to_dict() for p in products]

def get_product_by_id(product_id):
    with Session(engine) as session:
        product = session.scalars(select(Product).where(Product.id == product_id)).first()
        if product is None:
            return None
        return product.to_dict()


def delete_product(product_id):
    with Session(engine) as session:
        result =  session.execute(delete(Product).where(Product.id == product_id))
        session.commit()
        return result.rowcount > 0

def create_product(name, price, stock):
    with Session(engine) as session:
        product = Product(name=name , price=price , stock=stock)
        session.add(product)
        session.commit()
        session.refresh(product)
        return product.to_dict()

def update_product(product_id , name=None, price=None, stock=None):
    with Session(engine) as session:
        product = session.get(Product, product_id)
        if product is None:
            return None
        if name is not None:
            product.name = name
        if price is not None:
            product.price = price
        if stock is not None:
            product.stock = stock
        session.commit()
        session.refresh(product)
        return product.to_dict()

def increase_stock(product_id, quantity):
    with Session(engine) as session:
        product = session.get(Product, product_id)
        if product is None:
            return None
        product.stock += quantity
        session.commit()
        session.refresh(product)
        return product.to_dict()

def decrease_stock(product_id, quantity):
    with Session(engine) as session:
        product = session.get(Product, product_id)
        if product is None:
            return None
        product.stock -= quantity
        session.commit()
        session.refresh(product)
        return product.to_dict()
