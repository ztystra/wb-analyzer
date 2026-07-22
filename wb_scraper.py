"""
WB Scraper — Парсер товаров с Wildberries.
Парсит HTML страниц товаров: цены, рейтинги, отзывы, характеристики.
"""

import json
import time
from pathlib import Path
from typing import Optional
from dataclasses import dataclass, asdict, field
from datetime import datetime

import requests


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
        self.cache_dir = Path("./cache")
        self.cache_dir.mkdir(exist_ok=True)

    def get_product(self, article: str) -> Optional[Product]:
        """Получить данные товара по артикулу."""
        # Проверяем кэш
        cache_file = self.cache_dir / f"{article}.json"
        if cache_file.exists():
            data = json.loads(cache_file.read_text())
            # Кэш на 1 час
            if time.time() - data.get("cached_at", 0) < 3600:
                return Product(**{k: v for k, v in data.items() if k != "cached_at"})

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

        except Exception as e:
            print(f"❌ Error scraping article {article}: {e}")
            return None

    def search_products(self, query: str, limit: int = 10) -> list[Product]:
        """Поиск товаров по запросу."""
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

        except Exception as e:
            print(f"❌ Error searching: {e}")
            return []

    def get_price_history(self, article: str, days: int = 30) -> list[dict]:
        """Получить историю цен (заглушка — WB не даёт историю бесплатно)."""
        # WB API не предоставляет историю цен напрямую
        # Для реального проекта нужен сторонний сервис или ежедневный парсинг
        return [
            {
                "date": datetime.now().isoformat(),
                "price": 0,
                "note": "History tracking requires daily scraping",
            }
        ]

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
