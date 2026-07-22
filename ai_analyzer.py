"""
AI Analyzer — Анализ товаров с помощью DeepSeek/Groq API.
Генерирует рекомендации по ценообразованию и описания.
"""

import os

from openai import OpenAI


class AIAnalyzer:
    """AI анализатор товаров."""

    def __init__(self):
        # DeepSeek API (primary)
        self.deepseek_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.deepseek_client = (
            OpenAI(api_key=self.deepseek_key, base_url="https://api.deepseek.com")
            if self.deepseek_key
            else None
        )

        # Groq API (free fallback)
        self.groq_key = os.getenv("GROQ_API_KEY", "")
        self.groq_client = (
            OpenAI(api_key=self.groq_key, base_url="https://api.groq.com/openai/v1")
            if self.groq_key
            else None
        )

        # Models
        self.deepseek_model = "deepseek-chat"
        self.groq_model = "llama-3.1-8b-instant"

    def analyze_pricing(self, product: dict, competitors: list) -> str:
        """Проанализировать ценообразование."""
        prompt = f"""
Проанализируй товар и конкурентов на маркетплейсе Wildberries.

Товар:
- Название: {product.get('name')}
- Бренд: {product.get('brand')}
- Цена: {product.get('price')}₽ (скидка {product.get('discount')}%)
- Рейтинг: {product.get('rating')}/5 ({product.get('reviews_count')} отзывов)
- Продаж: {product.get('sales_count')}

Конкуренты ({len(competitors)} шт.):
{chr(10).join([f"- {c.get('name')} ({c.get('brand')}): {c.get('price')}₽, рейтинг {c.get('rating')}" for c in competitors[:5]])}

Дай рекомендации:
1. Оптимальная цена (ниже/выше/текущая)
2. Сильные стороны товара
3. Слабые стороны по сравнению с конкурентами
4. Рекомендации по улучшению карточки

Ответь на русском, кратко и по делу.
"""
        return self._query(prompt)

    def generate_description(self, product: dict) -> str:
        """Сгенерировать описание товара."""
        prompt = f"""
Сгенерируй продающее описание для товара на Wildberries.

Товар:
- Название: {product.get('name')}
- Бренд: {product.get('brand')}
- Характеристики: {product.get('characteristics', {})}

Требования:
- Длина: 1500-2000 символов
- Стиль: продающий, с эмодзи
- Структура: заголовок → преимущества → характеристики → призыв к действию
- Уникальность: не копировать стандартные описания

Сгенерируй описание на русском языке.
"""
        return self._query(prompt)

    def generate_seo_keywords(self, product: dict) -> str:
        """Сгенерировать SEO ключевые слова."""
        prompt = f"""
Сгенерируй SEO ключевые слова для товара на Wildberries.

Товар:
- Название: {product.get('name')}
- Бренд: {product.get('brand')}
- Категория: {product.get('category', 'неизвестно')}

Нужно:
- 10-15 ключевых фраз
- С учетом поисковых запросов покупателей
- Разные формулировки (одиночные слова, словосочетания)

Формат: каждая фраза с новой строки.
"""
        return self._query(prompt)

    def _query(self, prompt: str) -> str:
        """Выполнить запрос к LLM."""
        messages = [
            {
                "role": "system",
                "content": "Ты эксперт по e-commerce и маркетплейсам. Отвечай на русском языке.",
            },
            {"role": "user", "content": prompt},
        ]

        # Пробуем DeepSeek, потом Groq
        if self.deepseek_client:
            try:
                response = self.deepseek_client.chat.completions.create(
                    model=self.deepseek_model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=2000,
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"⚠️ DeepSeek failed: {e}. Trying Groq...")

        if self.groq_client:
            try:
                response = self.groq_client.chat.completions.create(
                    model=self.groq_model,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=2000,
                )
                return response.choices[0].message.content
            except Exception as e:
                print(f"⚠️ Groq failed: {e}")

        return "❌ Не удалось получить ответ. Проверьте API ключи."
