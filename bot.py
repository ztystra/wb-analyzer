"""
WB-Analyzer Bot — Telegram бот для анализа товаров Wildberries.
"""

import os
import logging
from pathlib import Path

from dotenv import load_dotenv
from telegram import Update, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application, CommandHandler, MessageHandler, ContextTypes, filters
)

from wb_scraper import WBScraper
from ai_analyzer import AIAnalyzer

# Load env
load_dotenv()

# Logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Keyboard
main_keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🔍 Поиск товара"), KeyboardButton("📊 Анализ конкурентов")],
        [KeyboardButton("💡 Сгенерировать описание"), KeyboardButton("🏷 SEO ключевые слова")],
        [KeyboardButton("📋 Мои товары"), KeyboardButton("❓ Помощь")]
    ],
    resize_keyboard=True
)

# State
user_products = {}  # user_id -> last product


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start."""
    await update.message.reply_text(
        "🔍 **WB-Analyzer** — AI анализатор товаров Wildberries\n\n"
        "Отправьте артикул товара или ссылку для начала анализа.\n\n"
        "**Команды:**\n"
        "/start — Начало\n"
        "/help — Помощь\n\n"
        "Или используйте кнопки меню 👇",
        reply_markup=main_keyboard,
        parse_mode="Markdown"
    )


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help."""
    await update.message.reply_text(
        "**Как пользоваться:**\n\n"
        "1️⃣ Отправьте артикул товара (например: 12345678)\n"
        "2️⃣ Или ссылку на товар Wildberries\n"
        "3️⃣ Выберите действие из меню\n\n"
        "**Возможности:**\n"
        "• 🔍 Поиск товаров по запросу\n"
        "• 📊 Анализ конкурентов и цен\n"
        "• 💡 Генерация продающих описаний\n"
        "• 🏷 SEO ключевые слова\n"
        "• 📋 Отслеживание цен\n\n"
        "**Стоимость:**\n"
        "• Free: Groq API (14,400 запросов/день)\n"
        "• Paid: DeepSeek (~300₽/мес) для лучшего анализа",
        parse_mode="Markdown"
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сообщений."""
    text = update.message.text.strip()
    user_id = update.effective_user.id

    # Menu buttons
    if text == "🔍 Поиск товара":
        await update.message.reply_text(
            "Отправьте артикул товара или поисковый запрос:"
        )
        return

    if text == "📊 Анализ конкурентов":
        product = user_products.get(user_id)
        if not product:
            await update.message.reply_text(
                "Сначала отправьте артикул товара для анализа."
            )
            return

        await update.message.reply_text("🔄 Анализирую конкурентов...")

        scraper = WBScraper()
        analysis = scraper.analyze_competitors(product.article)

        if "error" in analysis:
            await update.message.reply_text(f"❌ {analysis['error']}")
            return

        analyzer = AIAnalyzer()
        result = analyzer.analyze_pricing(
            analysis["product"],
            analysis["competitors"]
        )

        await update.message.reply_text(
            f"📊 **Анализ конкурентов:**\n\n"
            f"**Товар:** {product.name}\n"
            f"**Цена:** {product.price}₽ (скидка {product.discount}%)\n"
            f"**Рейтинг:** {product.rating}/5\n\n"
            f"---\n\n"
            f"{result}",
            parse_mode="Markdown"
        )
        return

    if text == "💡 Сгенерировать описание":
        product = user_products.get(user_id)
        if not product:
            await update.message.reply_text(
                "Сначала отправьте артикул товара."
            )
            return

        await update.message.reply_text("🔄 Генерирую описание...")

        analyzer = AIAnalyzer()
        from dataclasses import asdict
        result = analyzer.generate_description(asdict(product))

        await update.message.reply_text(
            f"💡 **Описание для товара:**\n\n{result}",
            parse_mode="Markdown"
        )
        return

    if text == "🏷 SEO ключевые слова":
        product = user_products.get(user_id)
        if not product:
            await update.message.reply_text(
                "Сначала отправьте артикул товара."
            )
            return

        await update.message.reply_text("🔄 Генерирую SEO ключевые слова...")

        analyzer = AIAnalyzer()
        from dataclasses import asdict
        result = analyzer.generate_seo_keywords(asdict(product))

        await update.message.reply_text(
            f"🏷 **SEO ключевые слова:**\n\n{result}",
            parse_mode="Markdown"
        )
        return

    if text == "📋 Мои товары":
        if user_id in user_products:
            product = user_products[user_id]
            await update.message.reply_text(
                f"📋 **Последний товар:**\n\n"
                f"**Артикул:** {product.article}\n"
                f"**Название:** {product.name}\n"
                f"**Бренд:** {product.brand}\n"
                f"**Цена:** {product.price}₽\n"
                f"**Рейтинг:** {product.rating}/5\n",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text("Пока нет товаров. Отправьте артикул.")
        return

    if text == "❓ Помощь":
        await help_cmd(update, context)
        return

    # Try to find product by article or search
    await update.message.reply_text("🔍 Ищу товар...")

    scraper = WBScraper()

    # Check if it's an article number (digits only)
    if text.isdigit():
        product = scraper.get_product(text)
    else:
        # Search by name
        products = scraper.search_products(text, limit=1)
        product = products[0] if products else None

    if not product:
        await update.message.reply_text(
            "❌ Товар не найден.\n\n"
            "Попробуйте:\n"
            "• Отправить артикул (например: 12345678)\n"
            "• Отправить ссылку на товар\n"
            "• Название товара для поиска"
        )
        return

    # Save product
    user_products[user_id] = product

    await update.message.reply_text(
        f"✅ **Товар найден!**\n\n"
        f"**Артикул:** {product.article}\n"
        f"**Название:** {product.name}\n"
        f"**Бренд:** {product.brand}\n"
        f"**Цена:** {product.price}₽ (скидка {product.discount}%)\n"
        f"**Рейтинг:** {product.rating}/5 ({product.reviews_count} отзывов)\n"
        f"**Продаж:** {product.sales_count}\n\n"
        f"---\n"
        f"Выберите действие из меню 👇",
        reply_markup=main_keyboard,
        parse_mode="Markdown"
    )


def main():
    """Запуск бота."""
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        print("❌ TELEGRAM_BOT_TOKEN не установлен!")
        return

    app = Application.builder().token(token).build()

    # Handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    # Run
    print("🤖 WB-Analyzer Bot started!")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
