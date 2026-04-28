import logging
import random
import asyncio
import os
import time
from aiogram import Bot, Dispatcher, types, F
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.filters import Command
from aiogram.types import FSInputFile
from dotenv import load_dotenv
import nest_asyncio

nest_asyncio.apply()
load_dotenv()

logging.basicConfig(level=logging.INFO)

API_TOKEN = os.getenv('BOT_TOKEN')
PATH_TO_IELTS_BOOK = os.getenv('BOOK_PATH', 'WT.pdf')

LOCAL_VOICES_DIR = 'temp_voices'
DRIVE_VOICES_DIR = os.getenv('DRIVE_VOICES_DIR', '/content/drive/MyDrive/kazakh_voice_dataset')

bot = Bot(token=API_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)

# --- БАЗА ДАННЫХ ФРАЗ ---
CAT_DATES = [
    "Менде запись жиырма үшінші августқа тұр.", "Сабақ тоғыз ноль-нольде басталады ғой.",
    "Ол маған он бесінші числода хабарласамын деген.", "Жиналысты третье числоға ауыстырайықшы, өтініш.",
    "Мен первый майда ауылға кетемін.", "Сенде соңғы срок жиырмасыншы декабрь емес пе?",
    "Второго февраля кездесейікші.", "Маған документтер тридцатый апрельге дейін керек.",
    "Концерт сегізінші июньде болады екен.", "Менің туған күнім жиырмасыншы октябрьде.",
    "Пятый число күні ақша түсу керек.", "Сағат төрт жарымда ЦОН-ның алдында күтемін.",
    "Сабақтарың бірінші сентябрьде бастала ма?", "Біз жиырма жетінші июльде барамыз ба?",
    "Маған сағат беске қарай звондашы.", "Ол жаққа десятый числодан кейін барған дұрыс.",
    "Автобус он бес минуттан кейін келеді.", "Отырыс жетінші мартқа жоспарланған.",
    "Сағат екі жарымда обедке шығамыз ба?"
]

CAT_DAILY = [
    "Маған Каспиге жиырма мың теңге перекинь.", "Мен локация жібердім, сол бойынша келе бер.",
    "Таксистке айтшы, подъездің қасына подьехать етсін.", "Мен заказ беріп қойдым, қазір курьер келеді.",
    "Сенде наличка бар ма? Маған жүз теңге керек болып тұр.", "Доставкамен тамақ заказ берейікші, тамақ істеуге ерініп тұрмын.",
    "Осы нөмірге едница салып жіберші, өтініш.", "Мен доставканы оплатить еттім, сен тек ала салшы.",
    "Курьер звондаса, кодты айта салшы", "Таксидің бағасы тым қымбат болып кетіпті ғой.",
    "Ол маған чек жібермеді, қалай тексеремін?", "Маған Каспий редпен алу керек болып тұр.",
    "Сен сдача алдың ба таксистен?", "Машазинен нан мен сүт ала салшы, өтініш.",
    "Мен заказды отменить еттім, басқасын көрейік.", "Ол жерде терминал істемейді екен, тек наличка дейді.",
    "Маған аккаунттың паролін айтып жіберші.", "Мен сообщение жаздым, бірақ ол оқымады.",
    "Таксиге заказ салшы, менің телефоным сөніп қалды.", "Мен оплата жасадым, чек керек пе?",
    "Оған ватсаптан жаза салшы, тез жауап береді.", "Мен заказды алдым, бәрі дұрыс сияқты.",
    "Ол маған номер картасын жіберсін.", "Мен доставкамен жібере салдым, күтіп ал.",
    "Ол жерде парковка бар ма?", "Мен адресті дұрыс жазбаппын, қазір түзетейін.",
    "Маған Каспиге перевод жасашы, қарызға.", "Ол маған скидка жасап берді.",
    "Сенде Каспи голд бар ма?", "Мен очередьке тұрып қойдым, тез кел."
]

CAT_MIXED = [
    "Короче, мен ертең бара алмайтын сияқтымын.", "Ол по идее кеше келу керек еді ғой.",
    "Мен уже жолда келе жатырмын, он минутта боламын.", "В общем, бұл мәселені ертең шешеміз.",
    "Оған звондаудың вообще мәні жоқ, көтермейді.", "Мен бұл киноны уже көргенмін, қызық емес.",
    "Ол маған короче бәрін айтып берді.", "По идее, біз бүгін үлгеруіміз керек еді.",
    "Сен оны вообще танисың ба? Кім ол?", "В общем, мен келістім, ертең бастаймыз.",
    "Ол уже кетіп қалды, сен кешіктің.", "Короче, маған мына жұмыс мүлдем ұнамайды.",
    "Ол жаққа барудың вообще қажеті жоқ.", "По идее, бәрі жақсы болу керек еді.",
    "Сен оған уже хабарластың ба?", "Короче, маған тезірек шешім қабылдау керек.",
    "Ол в общем маған ренжіп жүр екен.", "Мен оған вообще сенбеймін, алдап кетеді.",
    "По идее, біздің уақытымыз өте аз.", "Ол маған уже бәрін түсіндірді.",
    "Короче, ертең сағат бесте кездесеміз.", "Ол жұмыстан уже шығып кетті.",
    "Маған бұл нұсқа вообще ұнап тұрған жоқ.", "По идее, ол кеше звондау керек еді.",
    "В общем, мен бәрін дайындап қойдым.", "Мен оны уже көптен бері көрген жоқпын.",
    "Короче, сенсіз бара беретін болдық.", "Ол маған вообще жауап берген жоқ.",
    "По идее, біз ертерек шығуымыз керек еді.", "Сен уже шешім қабылдадың ба?",
    "В общем, бәрі біз ойлағаннан да қиын болды.", "Мен бұны вообще күтпеген едім.",
    "Короче, бүгін кешке бос емеспін.", "Ол уже бәрін шешіп қойыпты ғой.",
    "По идее, бұл заңсыз емес пе?", "Мен онымен вообще сөйлескім келмейді.",
    "В общем, бәрі жақсы аяқталды.", "Сен оған уже айттың ба бұл туралы?",
    "Короче, мен шаршадым, үйге қайтамын.", "Ол по идее жақсы бала, бірақ мінезі қиын."
]


# --- СОСТОЯНИЯ ---
class RecordStates(StatesGroup):
    waiting_consent = State()
    recording = State()


# --- /start ---
@dp.message(Command("start"))
async def start_cmd(message: types.Message, state: FSMContext):
    await state.set_state(RecordStates.waiting_consent)

    kb = [
        [types.KeyboardButton(text="✅ Келісемін / Согласен")],
        [types.KeyboardButton(text="❌ Келіспеймін / Не согласен")]
    ]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True, one_time_keyboard=True)

    await message.answer(
        "👋 *Сәлем! / Привет!*\n\n"
        "Бұл бот — шала қазақша сөйлеуді зерттейтін ғылыми жоба үшін дауыстық деректер жинайды.\n"
        "_(Этот бот собирает голосовые данные для научного исследования разговорного «шала-казахского» языка.)_\n\n"
        "📋 *Деректерді пайдалану туралы:*\n"
        "• Сенің дауысың 5 қысқа фразаны оқып жазылады\n"
        "• Жазбалар жабық Google Drive-та сақталады\n"
        "• Болашақта датасет ашық ғылыми ресурс ретінде HuggingFace-те жарияланады\n"
        "• Дербес деректер (аты, телефон) *жиналмайды* — тек аудио + мәтін\n"
        "• Зерттеу жетекшісі: *Taubaldy Darkhan* (plovkrap@gmail.com)\n\n"
        "❓ *Сұрақ болса* — маған жаза аласың: @DarkhanEdu\n\n"
        "Жалғастыру үшін төмендегі батырманы бас 👇",
        parse_mode="Markdown",
        reply_markup=keyboard
    )


# --- Согласие дано ---
@dp.message(RecordStates.waiting_consent, F.text == "✅ Келісемін / Согласен")
async def consent_given(message: types.Message, state: FSMContext):
    await state.update_data(
        consent=True,
        consent_time=int(time.time()),
        user_id=message.from_user.id,
        username=message.from_user.username or "no_username"
    )

    try:
        os.makedirs(DRIVE_VOICES_DIR, exist_ok=True)
        consent_log_path = os.path.join(DRIVE_VOICES_DIR, "consent_log.txt")
        with open(consent_log_path, 'a', encoding='utf-8') as f:
            f.write(
                f"CONSENT | user_id={message.from_user.id} | "
                f"username={message.from_user.username or 'no_username'} | "
                f"time={int(time.time())}\n"
            )
    except Exception as e:
        logging.warning(f"Не удалось записать consent_log: {e}")

    kb = [[types.KeyboardButton(text="🎙️ Начать запись (Record)")]]
    keyboard = types.ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True, one_time_keyboard=True)

    await message.answer(
        "✅ *Рахмет! Келісім белгіленді.*\n\n"
        "Бастауға дайын болсаң, төмендегі батырманы бас 👇",
        parse_mode="Markdown",
        reply_markup=keyboard
    )


# --- Согласие отклонено ---
@dp.message(RecordStates.waiting_consent, F.text == "❌ Келіспеймін / Не согласен")
async def consent_declined(message: types.Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Түсінікті, қатысудан бас тарттың. Бот тоқтатылды.\n"
        "_(Понял, ты отказался от участия. Бот остановлен.)_\n\n"
        "Сұрақ болса: plovkrap@gmail.com",
        parse_mode="Markdown",
        reply_markup=types.ReplyKeyboardRemove()
    )


# --- Начало записи ---
@dp.message(F.text == "🎙️ Начать запись (Record)")
@dp.message(Command("record"))
async def start_recording(message: types.Message, state: FSMContext):
    phrase_1 = random.choice(CAT_DATES)
    phrase_2 = random.choice(CAT_DAILY)
    phrases_3_4_5 = random.sample(CAT_MIXED, 3)

    selected_phrases = [phrase_1, phrase_2] + phrases_3_4_5
    random.shuffle(selected_phrases)

    await state.update_data(phrases=selected_phrases, current_idx=0)
    await state.set_state(RecordStates.recording)

    await message.answer("Керемет! Бастаймыз.", reply_markup=types.ReplyKeyboardRemove())
    await message.answer(
        f"1-ші фразаны қайталап, голосовой жібер:\n\n*\"{selected_phrases[0]}\"*",
        parse_mode="Markdown"
    )


# --- Обработка голосовых сообщений ---
@dp.message(RecordStates.recording, F.voice)
async def handle_voice(message: types.Message, state: FSMContext):
    data = await state.get_data()
    phrases = data['phrases']
    current_idx = data['current_idx']
    current_phrase_text = phrases[current_idx]

    try:
        os.makedirs(LOCAL_VOICES_DIR, exist_ok=True)
        os.makedirs(DRIVE_VOICES_DIR, exist_ok=True)

        voice_file = await bot.get_file(message.voice.file_id)

        timestamp = int(time.time())
        base_name = f"user_{message.from_user.id}_{timestamp}_step_{current_idx}"

        drive_voice_path = os.path.join(DRIVE_VOICES_DIR, f"{base_name}.ogg")
        drive_text_path = os.path.join(DRIVE_VOICES_DIR, f"{base_name}.txt")

        await bot.download_file(voice_file.file_path, drive_voice_path)

        with open(drive_text_path, 'w', encoding='utf-8') as f:
            f.write(current_phrase_text)

        logging.info(f"Сохранено: {base_name}")

    except Exception as e:
        logging.error(f"Ошибка сохранения: {e}")

    current_idx += 1

    if current_idx < 5:
        await state.update_data(current_idx=current_idx)
        next_phrase = phrases[current_idx]
        await message.answer(
            f"Қабылданды! Келесі ({current_idx + 1}-ші) фразаны наговорить ет:\n\n*\"{next_phrase}\"*",
            parse_mode="Markdown"
        )
    else:
        await state.clear()
        await message.answer(
            "Керемет! Сен барлық 5 фразаны жазып шықтың! 🥳\n"
            "Аудио мен мәтіндер сақталды.\n\n"
            "Зерттеуге үлес қостың — рахмет! 🙏"
        )

        try:
            if os.path.exists(PATH_TO_IELTS_BOOK):
                book_file = FSInputFile(PATH_TO_IELTS_BOOK)
                await message.answer_document(book_file, caption="Уәде етілген кітабың. Сәттілік! 🍀")
            else:
                logging.warning("Книга не найдена по пути: " + PATH_TO_IELTS_BOOK)
        except Exception as e:
            logging.error(f"Ошибка отправки книги: {e}")


async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    print("🤖 Бот запущен!")
    await dp.start_polling(bot)


if __name__ == '__main__':
    try:
        asyncio.run(main())
    except Exception as e:
        logging.error(f"Ошибка запуска: {e}")
