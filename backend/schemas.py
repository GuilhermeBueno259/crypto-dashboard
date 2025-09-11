from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List


class UserBase(BaseModel):
    username: str
    email: str


class UserCreate(UserBase):
    password: str


class User(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


class LoginRequest(BaseModel):
    username: str
    password: str


class CryptoCurrencyBase(BaseModel):
    coin_id: str
    symbol: str
    name: str
    current_price: Optional[float] = None
    market_cap: Optional[float] = None
    total_volume: Optional[float] = None
    price_change_percentage_24h: Optional[float] = None
    market_cap_rank: Optional[int] = None
    image: Optional[str] = None


class CryptoCurrency(CryptoCurrencyBase):
    id: int
    last_updated: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class CryptoCurrencyResponse(BaseModel):
    id: int
    coin_id: str
    symbol: str
    name: str
    current_price: Optional[float]
    market_cap: Optional[float]
    total_volume: Optional[float]
    price_change_percentage_24h: Optional[float]
    market_cap_rank: Optional[int]
    image: Optional[str]
    last_updated: datetime
    created_at: datetime

    class Config:
        from_attributes = True


class ImportResponse(BaseModel):
    status: str
    message: str
    records_imported: int
    created_at: datetime

    class Config:
        from_attributes = True


class MarketIndicators(BaseModel):
    total_cryptocurrencies: int
    total_market_cap: float
    average_price_change_24h: float
    top_gainers: List[CryptoCurrencyResponse]
    top_losers: List[CryptoCurrencyResponse]
    last_import: Optional[datetime]

    class Config:
        from_attributes = True


class CryptoFilter(BaseModel):
    symbol: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    min_market_cap: Optional[float] = None
    max_market_cap: Optional[float] = None
    min_volume: Optional[float] = None
    max_volume: Optional[float] = None
    min_price_change: Optional[float] = None
    max_price_change: Optional[float] = None
    limit: Optional[int] = 100
    offset: Optional[int] = 0


class StatusResponse(BaseModel):
    status: str
    message: str
    database_connected: bool
    last_import: Optional[datetime]
    total_records: int

    class Config:
        from_attributes = True


