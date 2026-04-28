# 🎙️ Kazakh-Russian Speech Dataset Bot

Telegram-бот для сбора датасета разговорной казахско-русской (шала-казахской) речи.

Пользователь читает вслух 5 случайных фраз на шала-казахском — бот сохраняет аудио (.ogg) и текст (.txt) парами для последующего обучения ASR-моделей.

---

## 📋 Как это работает

1. Пользователь запускает бота `/start`
2. Даёт согласие на участие в исследовании
3. Получает 5 случайных фраз из 3 категорий:
   - **Даты и время** — числа на казахском + русские названия месяцев
   - **Повседневные фразы** — бытовые ситуации (такси, доставка, переводы)
   - **Смешанные фразы** — русские вставки (короче, по идее, вообще, уже)
4. Записывает голосовое сообщение для каждой фразы
5. Файлы сохраняются в Google Drive: `user_{id}_{timestamp}_step_{N}.ogg` + `.txt`

---

## 🚀 Запуск

### 1. Клонировать репозиторий

```bash
git clone https://github.com/YOUR_USERNAME/TG-bot-for-collecting-dataset.git
cd TG-bot-for-collecting-dataset
```

### 2. Установить зависимости

```bash
pip install -r requirements.txt
```

### 3. Создать `.env` файл

```bash
cp .env.example .env
```

Заполнить `.env`:

```
BOT_TOKEN=your_telegram_bot_token_here
DRIVE_VOICES_DIR=/content/drive/MyDrive/kazakh_voice_dataset
BOOK_PATH=WT.pdf
```

### 4. Запустить

```bash
python bot.py
```

### Запуск в Google Colab (рекомендуется)

```python
from google.colab import drive
drive.mount('/content/drive')

!pip install -r requirements.txt
!python bot.py
```

---

## 📁 Структура проекта

```
├── bot.py               # Основной файл бота
├── requirements.txt     # Зависимости
├── .env.example         # Шаблон конфигурации
├── .gitignore           # Исключения для Git
├── LICENSE              # Лицензия MIT
└── README.md            # Документация
```

---

## 🗂️ Формат датасета

Каждая запись сохраняется двумя файлами:

| Файл | Описание |
|------|----------|
| `user_123_1700000000_step_0.ogg` | Аудиозапись голосового сообщения |
| `user_123_1700000000_step_0.txt` | Текст фразы, которую читал пользователь |
| `consent_log.txt` | Лог согласий участников |

---

## 🌐 О датасете

**Язык:** Шала-казахский (Shala-Kazakh) — разговорный микс казахского и русского языков, распространённый среди городских казахстанцев.

**Категории фраз:**
- Даты с русскими порядковыми числительными
- Бытовые ситуации (такси, Kaspi, доставка)
- Разговорные русские вставки (короче, уже, вообще, по идее)

**Планируется:** публикация датасета на [HuggingFace](https://huggingface.co/)

---

## 👤 Автор

**Taubaldy Darkhan**  
📧 plovkrap@gmail.com  
💬 Telegram: [@DarkhanEdu](https://t.me/DarkhanEdu)

---

## 📄 Лицензия

MIT License — см. [LICENSE](LICENSE)
