import os
import asyncio
from maxapi import Bot, Dispatcher
from maxapi.types import MessageCreated, UserAdded

# ================= НАСТРОЙКИ БОТА (МЕНЯТЬ ЗДЕСЬ) =================

TOKEN = os.getenv("BOT_TOKEN")

# 1. ГЛАВНОЕ МЕНЮ (срабатывает на: меню, помощь, старт, /help)
MENU_TEXT = """🧭 Помощник чата «Табун под контролем»

Напишите в чат любое из этих слов, и я пришлю информацию:

💰 **стоимость** — актуальные цены на трекеры
🛒 **как купить** — условия заказа, оплаты и доставки
📡 **трекеры** — описание моделей (АДМ50, Boston) и сравнение
🎬 **инструкция** — видеоуроки (включение, сим-карта, геозоны, поиск, крепление)"""

# 2. ЦЕНЫ (срабатывает на: стоимость, цена, прайс, сколько стоит)
PRICE_TEXT = """💰 Актуальная стоимость:

• АДМ50 — 15 000 руб.
• Boston — 9 000 руб.

По всем вопросам пишите администратору чата!"""

# 3. ПОКУПКА И ЗАКАЗ (срабатывает на: как купить, как заказать, где приобрести)
ORDER_TEXT = """🛒 Как купить и оформить заказ:

1. Напишите в личные сообщения администратору чата (укажите модель и количество).
2. Согласуем удобный способ оплаты и доставки.
3. Отправляем по всей России (СДЭК / Почта России) или самовывоз."""

# 4. ИНФОРМАЦИЯ О ТРЕКЕРАХ (срабатывает на: трекеры, о трекерах, модели, характеристики)
TRACKERS_TEXT = """📡 Информация о наших GPS-трекерах:

🔹 **АДМ50**
• Усиленный корпус и повышенная автономность.
• Отлично подходит для длительного выпаса и сложных условий.

🔹 **Boston**
• Компактный и лёгкий трекер.
• Удобен для повседневного контроля перемещений.

Чтобы посмотреть цены, напишите слово **стоимость**."""

# 5. ОБУЧАЮЩИЕ ВИДЕО (срабатывает на: видео, инструкция, как включить, симкарта, геозоны, на лошади и т.д.)
VIDEOS_TEXT = """🎬 Обучающие видеоинструкции:

1️⃣ Как включить и настроить трекер:
👉 https://ваша-ссылка-на-видео-1

2️⃣ Как правильно поменять сим-карту:
👉 https://ваша-ссылка-на-видео-2

3️⃣ Как установить геозоны в приложении:
👉 https://ваша-ссылка-на-видео-3

4️⃣ Как включить маршрут и идти к трекеру:
👉 https://ваша-ссылка-на-видео-4

5️⃣ Как надёжно закрепить трекер на лошади:
👉 https://ваша-ссылка-на-видео-5"""

# 6. АНТИСПАМ (слова и ссылки, которые удаляются у обычных участников)
STOP_WORDS = [
    "http://", "https://", "t.me/", "max.ru/", "://vk.com",
    "казино", "крипта", "ставки", "легкий заработок", "подработка на дому"
]

# =================================================================

bot = Bot(TOKEN)
dp = Dispatcher()

def get_member_name(member) -> str:
    if getattr(member, "first_name", None):
        return member.first_name
    if getattr(member, "name", None):
        return member.name
    if getattr(member, "user", None) and getattr(member.user, "first_name", None):
        return member.user.first_name
    return "Участник"

async def check_is_admin(chat_id: int, user_id: int) -> bool:
    members_data = await bot.get_chat_members(chat_id=chat_id)
    for member in members_data.members:
        if member.user_id == user_id and (member.is_admin or member.is_owner):
            return True
    return False

# ПРИВЕТСТВИЕ НОВИЧКОВ
@dp.user_added()
async def handle_new_user(event: UserAdded):
    if event.user.is_bot:
        return
    
    user_name = get_member_name(event.user)
    user_mention = f"[{user_name}](max://user/{event.user.user_id})"
    welcome_text = (
        f"👋 Добро пожаловать в чат «Табун под контролем», {user_mention}!\n\n"
        f"Чтобы посмотреть цены, условия заказа и видеоинструкции по трекерам, напишите в чат слово **меню**."
    )
    await bot.send_message(chat_id=event.chat_id, text=welcome_text, parse_mode="markdown")

# ОБРАБОТКА СООБЩЕНИЙ
@dp.message_created()
async def handle_messages(event: MessageCreated):
    text = event.message.body.text or ""
    text_lower = text.strip().lower()
    chat_id = event.message.recipient.chat_id
    sender_id = event.message.sender.user_id
    sender_name = get_member_name(event.message.sender)

    # А. АНТИСПАМ (администраторов не трогает, поэтому ссылки бота и админов не удалятся)
    is_admin = await check_is_admin(chat_id, sender_id)
    if not is_admin:
        for bad_word in STOP_WORDS:
            if bad_word in text_lower:
                try:
                    await event.message.delete()
                    mention = f"[{sender_name}](max://user/{sender_id})"
                    await bot.send_message(
                        chat_id=chat_id,
                        text=f"🚫 {mention}, сторонние ссылки и реклама в этом чате запрещены!",
                        parse_mode="markdown"
                    )
                except Exception as e:
                    print(f"Не удалось удалить сообщение: {e}")
                return

    # Б. МАССОВЫЙ ТЕГ @ALL (только админы)
    if text_lower.startswith("@all"):
        if not is_admin:
            await event.message.reply("⛔ Команду @all могут использовать только администраторы чата.")
            return
            
        members_data = await bot.get_chat_members(chat_id=chat_id)
        mentions = [
            f"[{get_member_name(m)}](max://user/{m.user_id})"
            for m in members_data.members if not m.is_bot
        ]
        
        if mentions:
            chunk_size = 50
            for i in range(0, len(mentions), chunk_size):
                chunk = mentions[i:i + chunk_size]
                header = "📢 Внимание всем!\n" if i == 0 else ""
                await event.message.answer(text=header + " ".join(chunk), parse_mode="markdown")
        return

    # В. ГЛАВНОЕ МЕНЮ
    menu_triggers = ["/start", "/help", "меню", "помощь", "команды", "справка"]
    if text_lower in menu_triggers:
        await event.message.reply(MENU_TEXT, parse_mode="markdown")
        return

    # Г. ЦЕНЫ
    price_triggers = ["стоимость", "цена", "прайс", "сколько стоит", "почем", "почём"]
    if len(text_lower) < 45 and any(w in text_lower for w in price_triggers):
        await event.message.reply(PRICE_TEXT)
        return

    # Д. КАК КУПИТЬ / ЗАКАЗАТЬ
    order_triggers = [
        "как купить", "как заказать", "где приобрести", "где купить",
        "как оформить", "хочу купить", "хочу заказать", "заказать трекер", "купить трекер"
    ]
    if len(text_lower) < 50 and any(w in text_lower for w in order_triggers):
        await event.message.reply(ORDER_TEXT)
        return

    # Е. ИНФОРМАЦИЯ О ТРЕКЕРАХ
    tracker_triggers = ["о трекерах", "трекеры", "модели", "характеристики", "отличия", "какой трекер"]
    if len(text_lower) < 50 and any(w in text_lower for w in tracker_triggers):
        await event.message.reply(TRACKERS_TEXT, parse_mode="markdown")
        return

    # Ж. ВИДЕОИНСТРУКЦИИ И НАСТРОЙКА
    video_triggers = [
        "видео", "инструкция", "инструкции", "обучение", "как включить",
        "симкарт", "сим-карт", "сим карт", "геозон", "идти к трекеру",
        "найти трекер", "закрепить", "на лошад", "крепить", "настроить"
    ]
    if len(text_lower) < 60 and any(w in text_lower for w in video_triggers):
        await event.message.reply(VIDEOS_TEXT)
        return

async def main():
    print("Бот запущен! Все разделы (меню, цены, заказ, трекеры, видео, антиспам, @all) активны.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
