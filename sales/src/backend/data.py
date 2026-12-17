import os
import json
from sqlalchemy import create_engine, select, String, Integer , delete, update
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, Session
import redis

DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///sales.db")
engine = create_engine(DATABASE_URL)


class Base(DeclarativeBase):
    pass

redis_client = redis.Redis.from_url(
    os.getenv("REDIS_URL", "redis://localhost:6379/0"),
    decode_responses=True
)


class Sale(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[str] = mapped_column(String(100))
    product_name: Mapped[str] = mapped_column(String(100), default="")
    quantity: Mapped[int]
    unit_price: Mapped[int]


    def to_dict(self):
        return {
            "id": self.id,
            "product_id": self.product_id,
            "quantity": self.quantity,
            "unit_price": self.unit_price,
            "total": self.unit_price * self.quantity,
        }


def init_db():
    Base.metadata.create_all(engine)

def get_sales():
    with Session(engine) as session:
        sales = session.scalars(select(Sale)).all()
        return [sale_record.to_dict() for sale_record in sales]

def get_sale_by_id(sale_id):
    with Session(engine) as session:
        sale_record = session.scalars(select(Sale).where(Sale.id == sale_id)).first()
        if sale_record is None:
            return None
        return sale_record.to_dict()


def delete_sale(sale_id):
    with Session(engine) as session:
        sale_record = session.get(Sale, sale_id)
        if sale_record is None:
            return False

        product_id = sale_record.product_id
        quantity = sale_record.quantity
        session.delete(sale_record)
        session.commit()
        event = {
            "action": "SALE_DELETED",
            "payload": {
                "product_id": product_id,
                "quantity": quantity
            }
        }
        redis_client.publish("sales_events", json.dumps(event))
        return True

def create_sale(product_id,quantity,unit_price):
    with Session(engine) as session:
        sale_record = Sale(product_id=product_id,quantity=quantity,unit_price=unit_price)
        session.add(sale_record)
        session.commit()
        event = {
            "action": "SALE_CREATED",
            "payload": {
                "product_id": sale_record.product_id,
                "quantity": sale_record.quantity
            }
        }
        redis_client.publish("sales_events", json.dumps(event))
        session.refresh(sale_record)
        return sale_record.to_dict()

def update_sale(sale_id , product_id=None, quantity=None, unit_price=None):
    with Session(engine) as session:
        sale_record = session.get(Sale, sale_id)
        if sale_record is None:
            return None
        if product_id is not None:
            sale_record.product_id = product_id
        if quantity is not None:
            sale_record.quantity = quantity
        if unit_price is not None:
            sale_record.unit_price = unit_price

        session.commit()
        event = {
            "action": "SALE_UPDATED",
            "payload": {
                "product_id": sale_record.product_id,
                "quantity": sale_record.quantity,
            }
        }
        redis_client.publish("sales_events", json.dumps(event))
        session.refresh(sale_record)
        return sale_record.to_dict()
