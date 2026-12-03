from sqlalchemy import Boolean, Column, Integer, String

from database import Base


class AdminUser(Base):
    __tablename__ = "admin_users"

    user_id = Column(String, primary_key=True)
    username = Column(String(80), nullable=False, unique=True, index=True)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, default="admin")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(String, nullable=False)


class RevokedToken(Base):
    __tablename__ = "revoked_tokens"

    jti = Column(String(64), primary_key=True)
    revoked_at = Column(String, nullable=False)
    expires_at = Column(Integer, nullable=False)
