from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc, asc
from typing import List, Optional
from models import CryptoCurrency, ImportLog, User
from schemas import CryptoFilter
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CryptoCRUD:
    def create_crypto(self, db: Session, crypto_data: dict) -> CryptoCurrency:
        existing_crypto = (
            db.query(CryptoCurrency)
            .filter(CryptoCurrency.coin_id == crypto_data["coin_id"])
            .first()
        )

        if existing_crypto:
            for key, value in crypto_data.items():
                if hasattr(existing_crypto, key):
                    setattr(existing_crypto, key, value)
            existing_crypto.last_updated = datetime.utcnow()
            db.commit()
            db.refresh(existing_crypto)
            return existing_crypto
        else:
            db_crypto = CryptoCurrency(**crypto_data)
            db.add(db_crypto)
            db.commit()
            db.refresh(db_crypto)
            return db_crypto

    def get_cryptos(self, db: Session, filters: CryptoFilter) -> List[CryptoCurrency]:
        query = db.query(CryptoCurrency)

        if filters.symbol:
            query = query.filter(CryptoCurrency.symbol.ilike(f"%{filters.symbol}%"))

        if filters.min_price is not None:
            query = query.filter(CryptoCurrency.current_price >= filters.min_price)
        if filters.max_price is not None:
            query = query.filter(CryptoCurrency.current_price <= filters.max_price)

        if filters.min_market_cap is not None:
            query = query.filter(CryptoCurrency.market_cap >= filters.min_market_cap)
        if filters.max_market_cap is not None:
            query = query.filter(CryptoCurrency.market_cap <= filters.max_market_cap)

        if filters.min_volume is not None:
            query = query.filter(CryptoCurrency.total_volume >= filters.min_volume)
        if filters.max_volume is not None:
            query = query.filter(CryptoCurrency.total_volume <= filters.max_volume)

        if filters.min_price_change is not None:
            query = query.filter(
                CryptoCurrency.price_change_percentage_24h >= filters.min_price_change
            )
        if filters.max_price_change is not None:
            query = query.filter(
                CryptoCurrency.price_change_percentage_24h <= filters.max_price_change
            )

        query = query.order_by(desc(CryptoCurrency.market_cap_rank))
        query = query.offset(filters.offset).limit(filters.limit)

        return query.all()

    def get_crypto_by_id(self, db: Session, crypto_id: int) -> Optional[CryptoCurrency]:
        return db.query(CryptoCurrency).filter(CryptoCurrency.id == crypto_id).first()

    def get_crypto_by_coin_id(
        self, db: Session, coin_id: str
    ) -> Optional[CryptoCurrency]:
        return (
            db.query(CryptoCurrency).filter(CryptoCurrency.coin_id == coin_id).first()
        )

    def get_top_gainers(self, db: Session, limit: int = 10) -> List[CryptoCurrency]:
        return (
            db.query(CryptoCurrency)
            .filter(CryptoCurrency.price_change_percentage_24h.isnot(None))
            .order_by(desc(CryptoCurrency.price_change_percentage_24h))
            .limit(limit)
            .all()
        )

    def get_top_losers(self, db: Session, limit: int = 10) -> List[CryptoCurrency]:
        return (
            db.query(CryptoCurrency)
            .filter(CryptoCurrency.price_change_percentage_24h.isnot(None))
            .order_by(asc(CryptoCurrency.price_change_percentage_24h))
            .limit(limit)
            .all()
        )

    def get_market_stats(self, db: Session) -> dict:
        total_cryptos = db.query(CryptoCurrency).count()

        total_market_cap = (
            db.query(CryptoCurrency)
            .filter(CryptoCurrency.market_cap.isnot(None))
            .with_entities(CryptoCurrency.market_cap)
            .all()
        )
        total_market_cap = sum(
            [row[0] for row in total_market_cap if row[0] is not None]
        )

        price_changes = (
            db.query(CryptoCurrency)
            .filter(CryptoCurrency.price_change_percentage_24h.isnot(None))
            .with_entities(CryptoCurrency.price_change_percentage_24h)
            .all()
        )
        avg_price_change = (
            sum([row[0] for row in price_changes]) / len(price_changes)
            if price_changes
            else 0
        )

        return {
            "total_cryptocurrencies": total_cryptos,
            "total_market_cap": total_market_cap,
            "average_price_change_24h": avg_price_change,
        }

    def get_last_import(self, db: Session) -> Optional[ImportLog]:
        return db.query(ImportLog).order_by(desc(ImportLog.created_at)).first()


class ImportLogCRUD:
    def create_log(
        self, db: Session, status: str, message: str, records_imported: int = 0
    ) -> ImportLog:
        log = ImportLog(
            status=status, message=message, records_imported=records_imported
        )
        db.add(log)
        db.commit()
        db.refresh(log)
        return log


class UserCRUD:
    def create_user(self, db: Session, user_data: dict) -> User:
        db_user = User(**user_data)
        db.add(db_user)
        db.commit()
        db.refresh(db_user)
        return db_user

    def get_user_by_username(self, db: Session, username: str) -> Optional[User]:
        return db.query(User).filter(User.username == username).first()

    def get_user_by_email(self, db: Session, email: str) -> Optional[User]:
        return db.query(User).filter(User.email == email).first()


crypto_crud = CryptoCRUD()
import_log_crud = ImportLogCRUD()
user_crud = UserCRUD()


