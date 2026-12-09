async def scheduler_task():
    stop_winter_date = datetime(2027, 2, 15, 23, 59)
    last_winter_day = None
    last_sim_month = None
    last_battery_month = None

    while True:
        now = datetime.now()

        # А. ЗИМНЕЕ ХРАНЕНИЕ (каждое воскресенье в 12:00 до 15 февраля 2027)
        if now <= stop_winter_date:
            if now.weekday() == 6 and now.hour == 12 and last_winter_day != now.date():
                try:
                    await bot.send_message(
                        chat_id=GROUP_CHAT_ID,
                        text=WINTER_STORAGE_TEXT,
                        attachments=[get_dm_redirect_keyboard()],
                        parse_mode="markdown"
                    )
                    last_winter_day = now.date()
                    print(f"Зимняя памятка отправлена в чат ({now.date()}).", flush=True)
                except Exception as e:
                    print(f"Ошибка отправки зимней памятки: {e}", flush=True)

        # Б. ОПЛАТА SIM-КАРТЫ И ЛИЧНОГО КАБИНЕТА (1-го числа каждого месяца в 12:00)
        current_ym = (now.year, now.month)
        if now.day == 1 and now.hour == 12 and last_sim_month != current_ym:
            await send_monthly_sim_reminder()
            last_sim_month = current_ym

        # В. ПАМЯТКА ПРО ДЕГРАДАЦИЮ И ЗАМЕНУ АКБ (9-го числа каждого месяца в 12:00)
        if now.day == 9 and now.hour == 12 and last_battery_month != current_ym:
            try:
                await bot.send_message(
                    chat_id=GROUP_CHAT_ID,
                    text=BATTERY_DEGRADATION_TEXT,
                    attachments=[get_dm_redirect_keyboard()],
                    parse_mode="markdown"
                )
                last_battery_month = current_ym
                print(f"Памятка про замену АКБ отправлена в чат ({now.date()}).", flush=True)
            except Exception as e:
                print(f"Ошибка отправки памятки про АКБ: {e}", flush=True)

        await asyncio.sleep(300)
