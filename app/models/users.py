from datetime import datetime

from sqlalchemy import BigInteger, Boolean, DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db.databases import Base
from app.models.enums import Department, Gender, Role


class User(Base):
    """백오피스에 로그인하는 의료진/관리자 계정 (ERD: users)"""
    __tablename__ = "users"

    # ERD에는 integer지만, xray_images.uploader_id(bigint)와 타입이 같아야 연결(FK)이 돼서 bigint로 맞춤
    id: Mapped[int] = mapped_column(BigInteger, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)        # 필수
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)           # 필수
    name: Mapped[str] = mapped_column(String(20), nullable=False)                       # 필수
    phone_number: Mapped[str] = mapped_column(String(20), unique=True, nullable=False)  # 필수
    gender: Mapped[Gender] = mapped_column(Enum(Gender), nullable=False)
    department: Mapped[Department] = mapped_column(Enum(Department), nullable=False)
    role: Mapped[Role] = mapped_column(Enum(Role), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    updated_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True, onupdate=func.now())