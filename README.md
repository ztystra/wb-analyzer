# 🔍 WB-Analyzer

[![CI](https://github.com/ztystra/wb-analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/ztystra/wb-analyzer/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Telegram Bot API](https://img.shields.io/badge/Telegram-Bot%20API-26A5E4.svg)](https://core.telegram.org/bots/api)
[![Wildberries](https://img.shields.io/badge/Wildberries-orange.svg)](https://www.wildberries.ru)

> **AI-анализатор товаров Wildberries — цены, конкуренты, описания, SEO.**  
> Парсит данные → анализирует конкурентов → генерирует рекомендации через DeepSeek/Groq.

---

## 🎯 Что это?

WB-Analyzer — это Telegram-бот с AI, который помогает продавцам на Wildberries анализировать товары, отслеживать конкурентов и генерировать продающие описания.

### Зачем это нужно?

| Без WB-Analyzer | С WB-Analyzer |
|----------------|---------------|
| Ручной поиск конкурентов (часы) | Автоматический анализ (секунды) |
| Угадывание оптимальной цены | AI рекомендации на основе данных |
| Генерация описаний вручную | Продающие тексты за секунду |
| Потеря времени на мониторинг | Telegram уведомления об изменениях |

---

## ✨ Возможности

- 🔍 **Поиск товаров** — по артикулу или названию
- 📊 **Анализ конкурентов** — цены, рейтинги, позиция на рынке
- 💡 **Генерация описаний** — продающие тексты с AI
- 🏷 **SEO ключевые слова** — поисковые фразы для карточки
- 💰 **Рекомендации по цене** — оптимальная стоимость товара
- 📈 **Отслеживание цен** — мониторинг изменений
- 🤖 **AI анализ** — DeepSeek + Groq (бесплатный fallback)
- 📋 **Управление товарами** — история и избранное

---

## 🚀 Быстрый старт

### 1. Клонируйте

```bash
git clone https://github.com/ztystra/wb-analyzer.git
cd wb-analyzer
```

### 2. Установите зависимости

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Настройте

```bash
cp .env.example .env
```

Отредактируйте `.env` — вставьте ключи:

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
GROQ_API_KEY=your_groq_key_here  # бесплатно
DEEPSEEK_API_KEY=your_key_here   # опционально
```

### 4. Запустите

```bash
python bot.py
```

---

## 📖 Как пользоваться

### Команды бота

| Действие | Описание |
|----------|----------|
| `/start` | Приветствие и главное меню |
| `/help` | Справка по использованию |
| 🔍 Поиск товара | Поиск по артикулу или названию |
| 📊 Анализ конкурентов | AI анализ рыночной позиции |
| 💡 Сгенерировать описание | Продающий текст для карточки |
| 🏷 SEO ключевые слова | Поисковые фразы |

### Примеры

**Поиск по артикулу:**
```
12345678
```

**Поиск по названию:**
```
无线耳机 bluetooth
```

**Анализ конкурентов:**
1. Найдите товар (артикул или название)
2. Нажмите «📊 Анализ конкурентов»
3. Получите AI рекомендации

---

## 🏗 Архитектура

```
wb-analyzer/
├── bot.py              # Telegram-бот (обработчики команд)
├── wb_scraper.py       # Парсер Wildberries (API + HTML)
├── ai_analyzer.py      # AI анализ (DeepSeek/Groq)
├── requirements.txt    # Зависимости
├── .env.example        # Шаблон конфигурации
├── .github/            # CI/CD и шаблоны
├── CONTRIBUTING.md     # Гайд для контрибьюторов
├── SECURITY.md         # Политика безопасности
├── CHANGELOG.md        # История изменений
└── README.md           # Эта документация
```

### Поток данных

```
Пользователь → Telegram → bot.py → wb_scraper.py
                                      ↓
                              Wildberries API
                                      ↓
                              ai_analyzer.py (DeepSeek/Groq)
                                      ↓
                              Рекомендации → Telegram → Пользователь
```

---

## 💰 Стоимость

| Компонент | Бесплатно | Платно |
|-----------|-----------|--------|
| Groq API | 14,400 запросов/день | — |
| DeepSeek API | 5M токенов (30 дней) | ~300₽/мес |
| Telegram Bot | Безлимитно | — |

**Бесплатный вариант:** Groq (14,400 запросов/день) — хватит для 90% задач.

---

## 🔧 Конфигурация

| Переменная | Описание | По умолчанию |
|------------|----------|--------------|
| `TELEGRAM_BOT_TOKEN` | Токен Telegram-бота | — |
| `DEEPSEEK_API_KEY` | API ключ DeepSeek | — |
| `GROQ_API_KEY` | API ключ Groq (бесплатно) | — |
| `CHROMA_DB_PATH` | Путь к кэшу | `./cache` |

---

## 🤝 Контрибьюция

Смотри [CONTRIBUTING.md](CONTRIBUTING.md) для подробностей.

---

## 📝 Лицензия

[MIT License](LICENSE) — используйте как угодно.

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=ztystra/wb-analyzer&type=Date)](https://star-history.com/#ztystra/wb-analyzer&Date)

---

**Сделано с 💜 [Меру](https://github.com/ztystra)**
