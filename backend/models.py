from sqlalchemy import Column, Integer, String, Float, DateTime, Text, Boolean
from sqlalchemy.sql import func
from database import Base


class CryptoCurrency(Base):
    __tablename__ = "crypto_currencies"

    id = Column(Integer, primary_key=True, index=True)
    coin_id = Column(String(100), unique=True, index=True, nullable=False)
    symbol = Column(String(20), nullable=False)
    name = Column(String(100), nullable=False)
    current_price = Column(Float)
    market_cap = Column(Float)
    total_volume = Column(Float)
    price_change_percentage_24h = Column(Float)
    market_cap_rank = Column(Integer)
    image = Column(String(500))
    last_updated = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())


class ImportLog(Base):
    __tablename__ = "import_logs"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(20), nullable=False)
    message = Column(Text)
    records_imported = Column(Integer, default=0)
    created_at = Column(DateTime, default=func.now())


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=func.now())


