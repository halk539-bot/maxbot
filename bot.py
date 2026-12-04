import os
import asyncio
from maxapi import Bot, Dispatcher
from maxapi.types import MessageCreated, UserAdded

# ================= НАСТРОЙКИ БОТА =================

# Токен берется автоматически из настроек Bothost
TOKEN = os.getenv("BOT_TOKEN")

# 1. ТЕКСТ ОТВЕТА НА ВОПРОСЫ О ЦЕНЕ ("стоимость", "сколько стоит" и т.д.)
PRICE_TEXT = """💰 Актуальная стоимость:

• АДМ50 — 15 000 руб.
• Boston — 9 000 руб.

По всем вопросам пишите администратору чата!"""

# 2. ТЕКСТ ОТВЕТА НА ВОПРОСЫ О ПОКУПКЕ ("как купить", "как заказать", "где приобрести")
ORDER_TEXT = """🛒 Как купить и оформить заказ:

1. Напишите в личные сообщения администратору чата (укажите модель трекера и количество).
2. Мы согласуем способ оплаты и доставки.
3. Отправляем по всей России (через Ozon и WB за наш счёт) или самовывоз в Абакане.
4. Напишите слово "Стоимость", чтобы узнать актуальные цены.

Для консультации пишите напрямую администратору!"""

# 3. СПИСОК ЗАПРЕЩЁННЫХ СЛОВ И ССЫЛОК (АНТИСПАМ)
STOP_WORDS = [
    "http://", "https://", "t.me/", "max.ru/", "://vk.com",
    "казино", "крипта", "ставки", "легкий заработок", "подработка на дому"
]

# ==================================================

bot = Bot(TOKEN)
dp = Dispatcher()

# Вспомогательная функция для безопасного получения имени участника
def get_member_name(member) -> str:
    if getattr(member, "first_name", None):
        return member.first_name
    if getattr(member, "name", None):
        return member.name
    if getattr(member, "user", None) and getattr(member.user, "first_name", None):
        return member.user.first_name
    return "Участник"

# Вспомогательная функция: проверяет, админ ли пользователь
async def check_is_admin(chat_id: int, user_id: int) -> bool:
    members_data = await bot.get_chat_members(chat_id=chat_id)
    for member in members_data.members:
        if member.user_id == user_id and (member.is_admin or member.is_owner):
            return True
    return False

# 1. ПРИВЕТСТВИЕ НОВИЧКОВ
@dp.user_added()
async def handle_new_user(event: UserAdded):
    if event.user.is_bot:
        return
    
    user_name = get_member_name(event.user)
    user_mention = f"[{user_name}](max://user/{event.user.user_id})"
    welcome_text = (
        f"👋 Добро пожаловать в чат «Табун под контролем», {user_mention}!\n\n"
        f"Рады видеть! Чтобы узнать цены, напишите **стоимость**, а чтобы узнать условия покупки — **как заказать**."
    )
    await bot.send_message(chat_id=event.chat_id, text=welcome_text, parse_mode="markdown")

# 2. ОБРАБОТКА СООБЩЕНИЙ: АНТИСПАМ, @ALL, СТОИМОСТЬ И ЗАКАЗ
@dp.message_created()
async def handle_messages(event: MessageCreated):
    text = event.message.body.text or ""
    text_lower = text.strip().lower()
    chat_id = event.message.recipient.chat_id
    sender_id = event.message.sender.user_id
    sender_name = get_member_name(event.message.sender)

    # --- БЛОК А: АНТИСПАМ (проверяем только не-админов) ---
    is_admin = await check_is_admin(chat_id, sender_id)
    if not is_admin:
        for bad_word in STOP_WORDS:
            if bad_word in text_lower:
                try:
                    await event.message.delete()
                    mention = f"[{sender_name}](max://user/{sender_id})"
                    await bot.send_message(
                        chat_id=chat_id,
                        text=f"🚫 {mention}, ссылки и реклама в этом чате запрещены!",
                        parse_mode="markdown"
                    )
                except Exception as e:
                    print(f"Не удалось удалить сообщение: {e}")
                return

    # --- БЛОК Б: МАССОВЫЙ ТЕГ @ALL ---
    if text_lower.startswith("@all"):
        if not is_admin:
            await event.message.reply("⛔ Команду @all могут использовать только администраторы чата.")
            return
            
        members_data = await bot.get_chat_members(chat_id=chat_id)
        mentions = []
        for m in members_data.members:
            if not m.is_bot:
                m_name = get_member_name(m)
                mentions.append(f"[{m_name}](max://user/{m.user_id})")
        
        if mentions:
            chunk_size = 50
            for i in range(0, len(mentions), chunk_size):
                chunk = mentions[i:i + chunk_size]
                header = "📢 Внимание всем!\n" if i == 0 else ""
                await event.message.answer(text=header + " ".join(chunk), parse_mode="markdown")
        return

    # --- БЛОК В: КОМАНДА "СТОИМОСТЬ" (ЗОЛОТАЯ СЕРЕДИНА) ---
    price_triggers = ["стоимость", "цена", "прайс", "сколько стоит", "почем", "почём"]
    if len(text_lower) < 45 and any(word in text_lower for word in price_triggers):
        await event.message.reply(PRICE_TEXT)
        return

    # --- БЛОК Г: КАК КУПИТЬ / ЗАКАЗАТЬ ---
    order_triggers = [
        "как купить", "как заказать", "где приобрести", "где купить",
        "как оформить", "хочу купить", "хочу заказать", "заказать трекер", "купить трекер"
    ]
    if len(text_lower) < 50 and any(word in text_lower for word in order_triggers):
        await event.message.reply(ORDER_TEXT)
        return

async def main():
    print("Бот запущен! Работают: @all, приветствие, антиспам, стоимость и заказ.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
