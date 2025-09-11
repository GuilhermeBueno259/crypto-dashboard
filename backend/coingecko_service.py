import httpx
from typing import List, Dict, Any
from database import settings
import logging
import asyncio

logger = logging.getLogger(__name__)


class CoinGeckoService:
    def __init__(self):
        self.base_url = settings.coingecko_api_url
        self.timeout = 5.0  # Reduzido para 5 segundos
        self.max_retries = 3  # Máximo de 3 tentativas

    async def _make_request_with_retry(self, client, url: str, params: dict, page: int):
        """Faz uma requisição com retry automático"""
        for attempt in range(self.max_retries):
            try:
                logger.info(f"Attempt {attempt + 1}/{self.max_retries} for page {page}")
                response = await client.get(url, params=params)
                logger.info(f"Response status: {response.status_code}")
                
                if response.status_code == 429:
                    wait_time = 2 ** attempt  # Backoff exponencial: 1s, 2s, 4s
                    logger.warning(f"Rate limit hit on page {page}. Waiting {wait_time} seconds...")
                    await asyncio.sleep(wait_time)
                    continue
                
                response.raise_for_status()
                return response
                
            except asyncio.TimeoutError:
                logger.warning(f"Timeout on attempt {attempt + 1} for page {page}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(1)
                    continue
                else:
                    raise
            except Exception as e:
                logger.warning(f"Error on attempt {attempt + 1} for page {page}: {e}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(1)
                    continue
                else:
                    raise
        
        raise Exception(f"Failed to fetch page {page} after {self.max_retries} attempts")

    async def get_crypto_data(
        self, page: int = 1, per_page: int = 100
    ) -> List[Dict[str, Any]]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.base_url}/coins/markets"
                params = {
                    "vs_currency": "brl",
                    "order": "market_cap_desc",
                    "per_page": per_page,
                    "page": page,
                    "sparkline": False,
                    "price_change_percentage": "24h",
                }

                response = await client.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                logger.info(
                    f"Successfully fetched {len(data)} cryptocurrencies from CoinGecko"
                )
                return data

        except httpx.HTTPError as e:
            logger.error(f"HTTP error while fetching data from CoinGecko: {e}")
            raise Exception(f"Failed to fetch data from CoinGecko: {e}")
        except Exception as e:
            logger.error(f"Unexpected error while fetching data from CoinGecko: {e}")
            raise Exception(f"Unexpected error: {e}")

    async def get_all_crypto_data(self, max_pages: int = 100) -> List[Dict[str, Any]]:
        """Busca todas as criptomoedas disponíveis da API do CoinGecko com rate limiting"""
        all_cryptos = []
        page = 1
        per_page = 100  # Reduzido para evitar rate limiting
        delay_between_requests = 1.2  # 1.2 segundos entre requisições
        
        try:
            logger.info(f"Starting to fetch all crypto data with timeout {self.timeout}s")
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                while True:
                    url = f"{self.base_url}/coins/markets"
                    params = {
                        "vs_currency": "brl",
                        "order": "market_cap_desc",
                        "per_page": per_page,
                        "page": page,
                        "sparkline": False,
                        "price_change_percentage": "24h",
                    }

                    logger.info(f"Fetching page {page} from {url} with params: {params}")
                    response = await self._make_request_with_retry(client, url, params, page)
                    data = response.json()
                    
                    # Se não há mais dados, parar
                    if not data:
                        break
                    
                    all_cryptos.extend(data)
                    logger.info(f"Fetched page {page}: {len(data)} cryptocurrencies (total: {len(all_cryptos)})")
                    
                    # Se retornou menos que o per_page, é a última página
                    if len(data) < per_page:
                        break
                    
                    page += 1
                    
                    # Limite de segurança para evitar loops infinitos
                    if page > max_pages:
                        logger.warning(f"Reached maximum page limit ({max_pages})")
                        break
                    
                    # Aguardar antes da próxima requisição para evitar rate limiting
                    logger.info(f"Waiting {delay_between_requests}s before next request...")
                    await asyncio.sleep(delay_between_requests)

                logger.info(f"Successfully fetched {len(all_cryptos)} total cryptocurrencies from CoinGecko")
                return all_cryptos

        except httpx.HTTPError as e:
            logger.error(f"HTTP error while fetching all data from CoinGecko: {e}")
            raise Exception(f"Failed to fetch all data from CoinGecko: {e}")
        except Exception as e:
            logger.error(f"Unexpected error while fetching all data from CoinGecko: {e}")
            raise Exception(f"Unexpected error: {e}")

    async def get_coin_by_id(self, coin_id: str) -> Dict[str, Any]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                url = f"{self.base_url}/coins/{coin_id}"
                params = {
                    "localization": False,
                    "tickers": False,
                    "market_data": True,
                    "community_data": False,
                    "developer_data": False,
                    "sparkline": False,
                    "vs_currency": "brl",
                }

                response = await client.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                return data

        except httpx.HTTPError as e:
            logger.error(f"HTTP error while fetching coin {coin_id}: {e}")
            raise Exception(f"Failed to fetch coin {coin_id}: {e}")
        except Exception as e:
            logger.error(f"Unexpected error while fetching coin {coin_id}: {e}")
            raise Exception(f"Unexpected error: {e}")

    def transform_coin_data(self, coin_data: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "coin_id": coin_data.get("id", ""),
            "symbol": coin_data.get("symbol", "").upper(),
            "name": coin_data.get("name", ""),
            "current_price": coin_data.get("current_price"),
            "market_cap": coin_data.get("market_cap"),
            "total_volume": coin_data.get("total_volume"),
            "price_change_percentage_24h": coin_data.get("price_change_percentage_24h"),
            "market_cap_rank": coin_data.get("market_cap_rank"),
            "image": coin_data.get("image"),
        }


