import os
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from sqlalchemy import String, create_engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column
from werkzeug.security import check_password_hash, generate_password_hash


DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///users.db")
JWT_SECRET = os.environ.get("JWT_SECRET")
JWT_ALGORITHM = "HS256"
engine = create_engine(DATABASE_URL)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[str] = mapped_column(String(36), unique=True, index=True)
    user_name: Mapped[str] = mapped_column(String(100), default="")
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password: Mapped[str] = mapped_column(String(255))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "user_name": self.user_name,
            "email": self.email,
        }


def init_db():
    Base.metadata.create_all(engine)


def create_user(user_name, email, password):
    user = User(
        user_id=str(uuid4()),
        user_name=user_name.strip(),
        email=email.strip().lower(),
        password=generate_password_hash(password),
    )
    with Session(engine) as session:
        session.add(user)
        try:
            session.commit()
        except IntegrityError:
            session.rollback()
            return None
        session.refresh(user)
        return user.to_dict()


def authenticate_user(email, password):
    with Session(engine) as session:
        user = session.scalars(
            select(User).where(User.email == email.strip().lower())
        ).first()
        if user is None or not check_password_hash(user.password, password):
            return None
        return user.to_dict()


def create_access_token(user_id, expires_minutes=1):
    if not JWT_SECRET:
        raise RuntimeError("JWT_SECRET must be set to create access tokens")
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "iat": now,
        "exp": now + timedelta(minutes=expires_minutes),
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)
