import asyncio
from maxapi import Bot, Dispatcher
from maxapi.types import MessageCreated, UserAdded

# ВСТАВЬТЕ СЮДА ВАШ ТОКЕН ВНУТРЬ КАВЫЧЕК
TOKEN = "f9LHodD0cOIbXme2Rt4QZk_WfNQfVuBG3mwqZnFsrAYZrAu6qQwmRoNTc-LdiPJJ1iFR2CqM5xuxvbSA9BnR"

bot = Bot(TOKEN)
dp = Dispatcher()

# 1. ПРИВЕТСТВИЕ НОВИЧКОВ
@dp.user_added()
async def handle_new_user(event: UserAdded):
    # Игнорируем, если в чат добавили самого бота
    if event.user.is_bot:
        return
    
    user_mention = f"[{event.user.name}](max://user/{event.user.user_id})"
    welcome_text = (
        f"👋 Добро пожаловать в чат «Табун под контролем», {user_mention}!\n\n"
        f"Рады видеть! Ознакомьтесь с закрепленными правилами и чувствуйте себя как дома."
    )
    await bot.send_message(chat_id=event.chat_id, text=welcome_text, parse_mode="markdown")

# 2. МАССОВЫЙ ТЕГ @ALL (ТОЛЬКО ДЛЯ АДМИНОВ)
@dp.message_created()
async def handle_all_tag(event: MessageCreated):
    text = event.message.body.text or ""
    
    if text.strip().lower().startswith("@all"):
        chat_id = event.message.recipient.chat_id
        sender_id = event.message.sender.user_id
        
        # Получаем список всех участников и их статусы
        members_data = await bot.get_chat_members(chat_id=chat_id)
        
        # Проверяем, является ли отправитель админом или владельцем чата
        is_admin = False
        for member in members_data.members:
            if member.user_id == sender_id and (member.is_admin or member.is_owner):
                is_admin = True
                break
        
        # Если написал обычный участник — вежливо отказываем
        if not is_admin:
            await event.message.reply("⛔ Команду @all могут использовать только администраторы чата.")
            return
            
        # Если написал админ — собираем всех участников
        mentions = []
        for member in members_data.members:
            if not member.is_bot:
                mentions.append(f"[{member.name}](max://user/{member.user_id})")
        
        if mentions:
            # Разбиваем по 50 человек на сообщение, чтобы MAX не обрезал длинный список
            chunk_size = 50
            for i in range(0, len(mentions), chunk_size):
                chunk = mentions[i:i + chunk_size]
                header = "📢 Внимание всем!\n" if i == 0 else ""
                await event.message.answer(text=header + " ".join(chunk), parse_mode="markdown")

async def main():
    print("Бот обновлен и запущен! Работают: @all (только админы) и приветствие новичков.")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
