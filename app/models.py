from sqlalchemy import Column, Integer, String
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, nullable=False, default="user")

    cert_subject = Column(String, nullable=True)
    cert_issuer = Column(String, nullable=True)
    cert_serial = Column(String, nullable=True)
    cert_valid_from = Column(String, nullable=True)
    cert_valid_to = Column(String, nullable=True)

    last_login = Column(String, nullable=True)