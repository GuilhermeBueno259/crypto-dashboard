from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List
import logging

from database import get_db, engine, settings
from models import Base
from schemas import (
    CryptoCurrencyResponse,
    ImportResponse,
    MarketIndicators,
    StatusResponse,
    CryptoFilter,
    UserCreate,
    User,
    Token,
)
from crud import crypto_crud, import_log_crud, user_crud
from auth import authenticate_user, create_access_token, get_current_user
from coingecko_service import CoinGeckoService

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Crypto Dashboard API",
    description="API para painel de criptomoedas consumindo dados do CoinGecko",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

coingecko_service = CoinGeckoService()


@app.get("/", response_model=dict)
async def root():
    return {"message": "Crypto Dashboard API", "version": "1.0.0"}


@app.post("/auth/register", response_model=User)
async def register(user: UserCreate, db: Session = Depends(get_db)):
    if user_crud.get_user_by_username(db, user.username):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered",
        )

    if user_crud.get_user_by_email(db, user.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered"
        )

    from auth import get_password_hash

    hashed_password = get_password_hash(user.password)
    user_data = {
        "username": user.username,
        "email": user.email,
        "hashed_password": hashed_password,
    }

    db_user = user_crud.create_user(db, user_data)
    return db_user


@app.post("/auth/login", response_model=Token)
async def login(username: str, password: str, db: Session = Depends(get_db)):
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=settings.access_token_expire_minutes)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}


@app.post("/importar", response_model=ImportResponse)
async def import_crypto_data(
    page: int = 1,
    per_page: int = 100,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        logger.info(f"Starting import for page {page}, per_page {per_page}")

        crypto_data = await coingecko_service.get_crypto_data(page, per_page)

        records_imported = 0
        for coin in crypto_data:
            try:
                transformed_data = coingecko_service.transform_coin_data(coin)
                crypto_crud.create_crypto(db, transformed_data)
                records_imported += 1
            except Exception as e:
                logger.error(f"Error processing coin {coin.get('id', 'unknown')}: {e}")
                continue

        import_log = import_log_crud.create_log(
            db,
            "success",
            f"Successfully imported {records_imported} records from page {page}",
            records_imported,
        )

        logger.info(
            f"Import completed successfully. Records imported: {records_imported}"
        )

        return ImportResponse(
            status="success",
            message=f"Successfully imported {records_imported} records",
            records_imported=records_imported,
            created_at=import_log.created_at,
        )

    except Exception as e:
        logger.error(f"Error during import: {e}")

        import_log = import_log_crud.create_log(
            db, "error", f"Import failed: {str(e)}", 0
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Import failed: {str(e)}",
        )


@app.get("/indicadores", response_model=MarketIndicators)
async def get_indicators(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
):
    try:
        stats = crypto_crud.get_market_stats(db)

        top_gainers = crypto_crud.get_top_gainers(db, 5)
        top_losers = crypto_crud.get_top_losers(db, 5)

        last_import = crypto_crud.get_last_import(db)

        return MarketIndicators(
            total_cryptocurrencies=stats["total_cryptocurrencies"],
            total_market_cap=stats["total_market_cap"],
            average_price_change_24h=stats["average_price_change_24h"],
            top_gainers=[CryptoCurrencyResponse.from_orm(coin) for coin in top_gainers],
            top_losers=[CryptoCurrencyResponse.from_orm(coin) for coin in top_losers],
            last_import=last_import.created_at if last_import else None,
        )

    except Exception as e:
        logger.error(f"Error getting indicators: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting indicators: {str(e)}",
        )


@app.get("/cryptos", response_model=List[CryptoCurrencyResponse])
async def get_cryptos(
    symbol: str = None,
    min_price: float = None,
    max_price: float = None,
    min_market_cap: float = None,
    max_market_cap: float = None,
    min_volume: float = None,
    max_volume: float = None,
    min_price_change: float = None,
    max_price_change: float = None,
    limit: int = 100,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        filters = CryptoFilter(
            symbol=symbol,
            min_price=min_price,
            max_price=max_price,
            min_market_cap=min_market_cap,
            max_market_cap=max_market_cap,
            min_volume=min_volume,
            max_volume=max_volume,
            min_price_change=min_price_change,
            max_price_change=max_price_change,
            limit=limit,
            offset=offset,
        )

        cryptos = crypto_crud.get_cryptos(db, filters)
        return [CryptoCurrencyResponse.from_orm(crypto) for crypto in cryptos]

    except Exception as e:
        logger.error(f"Error getting cryptos: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting cryptos: {str(e)}",
        )


@app.get("/status", response_model=StatusResponse)
async def get_status(db: Session = Depends(get_db)):
    try:
        from sqlalchemy import text
        db.execute(text("SELECT 1"))
        database_connected = True

        stats = crypto_crud.get_market_stats(db)
        last_import = crypto_crud.get_last_import(db)

        return StatusResponse(
            status="healthy",
            message="Application is running normally",
            database_connected=database_connected,
            last_import=last_import.created_at if last_import else None,
            total_records=stats["total_cryptocurrencies"],
        )

    except Exception as e:
        logger.error(f"Error checking status: {e}")
        return StatusResponse(
            status="unhealthy",
            message=f"Application error: {str(e)}",
            database_connected=False,
            last_import=None,
            total_records=0,
        )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
