"""
WB Scraper — Парсер товаров с Wildberries.
Парсит HTML страниц товаров: цены, рейтинги, отзывы, характеристики.

Использует внутренние API WB с задержками и ретраями для защиты от блокировки.
"""

import json
import random
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


@dataclass
class Product:
    """Данные товара."""

    article: str
    name: str
    brand: str
    price: float
    original_price: float
    discount: int
    rating: float
    reviews_count: int
    sales_count: int
    url: str
    image_url: str = ""
    category: str = ""
    characteristics: dict = field(default_factory=dict)
    scraped_at: str = ""

    def __post_init__(self):
        if not self.scraped_at:
            self.scraped_at = datetime.now().isoformat()


class WBScraper:
    """Парсер товаров с Wildberries."""

    BASE_URL = "https://www.wildberries.ru"
    DETAIL_URL = "https://card.wb.ru/cards/v2/detail"
    SEARCH_URL = "https://search.wb.ru/exactmatch/ru/common/v7/search"
    HEADERS = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36",
        "Accept": "application/json",
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update(self.HEADERS)

        # Retry strategy with backoff
        retry_strategy = Retry(
            total=3,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET"],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

        self.cache_dir = Path("./cache")
        self.cache_dir.mkdir(exist_ok=True)

    def _delay(self):
        """Случайная задержка между запросами (1-3 сек)."""
        time.sleep(random.uniform(1.0, 3.0))

    def get_product(self, article: str) -> Optional[Product]:
        """Получить данные товара по артикулу."""
        # Проверяем кэш
        cache_file = self.cache_dir / f"{article}.json"
        if cache_file.exists():
            data = json.loads(cache_file.read_text())
            # Кэш на 1 час
            if time.time() - data.get("cached_at", 0) < 3600:
                return Product(**{k: v for k, v in data.items() if k != "cached_at"})

        self._delay()  # Задержка перед запросом

        try:
            # WB API для детальной информации
            params = {
                "appType": "1",
                "curr": "rub",
                "dest": "-1257786",
                "spp": "30",
                "nm": article,
            }

            response = self.session.get(self.DETAIL_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            if not data.get("data", {}).get("products"):
                return None

            product_data = data["data"]["products"][0]

            # Парсим данные
            price_info = product_data.get("sizes", [{}])[0].get("price", {})
            price = price_info.get("total", 0) / 100
            original_price = price_info.get("basic", 0) / 100
            discount = (
                int((1 - price / original_price) * 100) if original_price > 0 else 0
            )

            product = Product(
                article=article,
                name=product_data.get("name", ""),
                brand=product_data.get("brand", ""),
                price=price,
                original_price=original_price,
                discount=discount,
                rating=product_data.get("reviewRating", 0),
                reviews_count=product_data.get("feedbacks", 0),
                sales_count=product_data.get("sale", 0),
                url=f"{self.BASE_URL}/catalog/{product_data.get('id', article)}/detail.aspx",
                image_url=f"https://basket-01.wbbasket.ru/vol{article[:4]}/part{article[:6]}/{article}/images/c246x328.jpg",
                category=product_data.get("subjectId", ""),
                characteristics={k: v for k, v in product_data.get("options", [])},
            )

            # Кэшируем
            cache_data = asdict(product)
            cache_data["cached_at"] = time.time()
            cache_file.write_text(json.dumps(cache_data, ensure_ascii=False, indent=2))

            return product

        except requests.exceptions.HTTPError as e:
            if e.response and e.response.status_code == 429:
                print(f"⚠️ Rate limited on article {article}, waiting 30s...")
                time.sleep(30)
                return self.get_product(article)  # Retry once
            print(f"❌ Error scraping article {article}: {e}")
            return None
        except Exception as e:
            print(f"❌ Error scraping article {article}: {e}")
            return None

    def search_products(self, query: str, limit: int = 10) -> list[Product]:
        """Поиск товаров по запросу."""
        self._delay()  # Задержка перед запросом

        try:
            params = {
                "ab_testing": "false",
                "appType": "1",
                "curr": "rub",
                "dest": "-1257786",
                "query": query,
                "resultset": "catalog",
                "spp": "30",
                "suppressSpellcheck": "false",
            }

            response = self.session.get(self.SEARCH_URL, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            products = []
            for item in data.get("data", {}).get("products", [])[:limit]:
                price_info = item.get("sizes", [{}])[0].get("price", {})
                price = price_info.get("total", 0) / 100
                original_price = price_info.get("basic", 0) / 100
                discount = (
                    int((1 - price / original_price) * 100) if original_price > 0 else 0
                )

                products.append(
                    Product(
                        article=str(item.get("id", "")),
                        name=item.get("name", ""),
                        brand=item.get("brand", ""),
                        price=price,
                        original_price=original_price,
                        discount=discount,
                        rating=item.get("reviewRating", 0),
                        reviews_count=item.get("feedbacks", 0),
                        sales_count=item.get("sale", 0),
                        url=f"{self.BASE_URL}/catalog/{item.get('id', '')}/detail.aspx",
                        image_url=f"https://basket-01.wbbasket.ru/vol{str(item.get('id', ''))[:4]}/part{str(item.get('id', ''))[:6]}/{item.get('id', '')}/images/c246x328.jpg",
                    )
                )

            return products

        except requests.exceptions.HTTPError as e:
            if e.response and e.response.status_code == 429:
                print(f"⚠️ Rate limited on search, waiting 30s...")
                time.sleep(30)
                return self.search_products(query, limit)  # Retry once
            print(f"❌ Error searching: {e}")
            return []
        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []

    def get_current_price(self, article: str) -> Optional[float]:
        """Получить текущую цену товара."""
        product = self.get_product(article)
        return product.price if product else None

    def analyze_competitors(self, article: str, limit: int = 5) -> dict:
        """Анализ конкурентов для товара."""
        product = self.get_product(article)
        if not product:
            return {"error": "Product not found"}

        # Ищем похожие товары
        similar = self.search_products(product.name, limit=limit)

        # Фильтруем самого себя
        similar = [p for p in similar if p.article != article]

        # Анализ цен
        prices = [p.price for p in similar if p.price > 0]
        avg_price = sum(prices) / len(prices) if prices else 0
        min_price = min(prices) if prices else 0
        max_price = max(prices) if prices else 0

        # Анализ рейтингов
        ratings = [p.rating for p in similar if p.rating > 0]
        avg_rating = sum(ratings) / len(ratings) if ratings else 0

        return {
            "product": asdict(product),
            "competitors": [asdict(p) for p in similar],
            "analysis": {
                "avg_price": round(avg_price, 2),
                "min_price": round(min_price, 2),
                "max_price": round(max_price, 2),
                "avg_rating": round(avg_rating, 2),
                "competitor_count": len(similar),
                "price_position": (
                    "ниже средней" if product.price < avg_price else "выше средней"
                ),
            },
        }
