import functools
print = functools.partial(print, flush=True)
import os
import json
import asyncio
from datetime import datetime
from maxapi import Bot, Dispatcher
from maxapi.types import MessageCreated, UserAdded, LinkButton, CallbackButton, MessageCallback, BotStarted, InputMedia, AttachmentUpload
from maxapi.utils.inline_keyboard import InlineKeyboardBuilder
from gigachat import GigaChat
from gigachat.models import Chat, Messages, MessagesRole

# ================= НАСТРОЙКИ БОТА (МЕНЯТЬ ЗДЕСЬ) =================

TOKEN = os.getenv("BOT_TOKEN")
GIGACHAT_KEY = os.getenv("GIGACHAT_CREDENTIALS")
BOT_URL = "https://max.ru/se15226857_bot"
ADMIN_URL = "https://max.ru/u/f9LHodD0cOIubGG9AMDbVCpd87QHH8HUG7S633uO5xIK38HZzK8_oQP3iGI"
ADMIN_ID = 53853553
STATS_FILE = "stats.json"
GROUP_CHAT_ID = -71928533829762

# 1. ГЛАВНОЕ МЕНЮ (срабатывает на: меню, помощь, старт, /help)
MENU_TEXT = """🧭 Помощник чата «Табун под контролем»

Напишите в чат любое из этих слов, и я пришлю информацию:

💰 **стоимость** — актуальные цены на трекеры
🛒 **как купить** — условия заказа, оплаты и доставки
📡 **трекеры** — краткое сравнение моделей (АДМ50 и Boston)
🔋 **адм50** — подробно про флагманский трекер ADM50
📍 **бостон** — подробно про автономный и доступный трекер Boston
🚰 **автопоилки** — каталог незамерзающих автопоилок Istok
🎬 **инструкция** — видеоуроки (включение, сим-карта, геозоны, поиск, крепление)"""

# 2. ЦЕНЫ (срабатывает на: стоимость, цена, прайс, сколько стоит)
PRICE_TEXT = """💰 Актуальная стоимость:

• АДМ50 — 15 000 руб.
• Boston — 9 000 руб.

👇 Нажмите кнопку ниже, чтобы задать вопрос или оформить заказ:"""

# 3. ПОКУПКА И ЗАКАЗ (срабатывает на: как купить, как заказать, где приобрести)
ORDER_TEXT = """🛒 Как купить и оформить заказ:

1. Нажмите кнопку ниже и напишите мне в личные сообщения (укажите модель и нужное количество).
2. Согласуем удобный способ оплаты и доставки.
3. Отправляем по всей России (Ozon / WB / СДЭК / Почта России) или самовывоз в Абакане."""

# 3.1. УСЛУГИ И КОМПЛЕКТУЮЩИЕ
SERVICES_TEXT = """🛠 **Услуги и комплектующие:**

⚙️ **Настройка и ремонт:**
• Диагностика трекера (удалённо или при отправке) — **300 руб.**
• Изменение интервала сна — **300 руб.**
• Чистка платы от влаги и окислов в УЗ-ванне — **1 000 руб.**
• Замена аккумулятора (АКБ) — **1 500 руб.**
• Замена SIM-отсека на microSIM (для АДМ50) — **1 500 руб.**

🎒 **Защита и крепление:**
• Влагозащитная противоударная коробка для АДМ50 — **1 000 руб.**
• Комплект «ремень + защитный карман» — **1 000 руб.**
• Пожарный рукав ДУ80 (отрез 1,5 метра) — **600 руб.**

👇 Нажмите кнопку ниже, чтобы заказать услугу или комплектующие:"""

CORROSION_CLEANING_TEXT = """💧 **Трекер «глючит», не выключается или быстро садится? Причина — влага и окислы на плате!**

Даже если трекер упал в воду или отсырел от конденсата, а вы его вовремя высушили — внутри на микросхемах остаются **солевые отложения и окислы**. Они невидимы без разбора, но притягивают влагу из воздуха и создают паразитные замыкания на плате.

**Главные признаки окислов внутри трекера:**
• **Не выключается** с кнопки или сам перезагружается;
• **Быстро разряжается** даже с новым аккумулятором;
• **Нестабильно ловит связь** или «зависает» на одной точке;
• **Греется** в выключенном состоянии или странно ведёт себя при зарядке.

⚠️ **Важно:** просто просушить трекер на батарее или протереть спиртом недостаточно — соли забиваются под ножки микросхем и продолжают разъедать дорожки.

🛠 **Профессиональная чистка и восстановление платы — 1 000 руб.**
Мы полностью разбираем прибор и проводим чистку в **ультразвуковой ванне со специальным раствором** для электроники, который безопасно вымывает соли из-под чипов и останавливает коррозию.

Если заметили похожие симптомы — привозите трекер лично (в Абакане) или отправляйте доставкой (СДЭК, Почта России, Ozon, WB).

👇 Нажмите кнопку ниже, чтобы написать мне в личные сообщения и записаться на обслуживание:"""

DIAGNOSTICS_TEMPLATE_TEXT = """🔍 **Заявка на диагностику трекера (300 руб.)**

Напишите ответным сообщением здесь **3 пункта** в свободной форме:

1️⃣ **Модель трекера** (ADM50, Boston или Шайба) и в чём проблема;
2️⃣ **Номер SIM-карты**, которая стоит в трекере;
3️⃣ **Ваш логин** от приложения (личного кабинета).

👇 Просто отправьте эти данные в чат ниже — я сразу передам заявку администратору!"""

# 3.3. ПАРТНЁР: КОННАЯ АМУНИЦИЯ (АБАКАН)
AMMUNITION_TEXT = """🐴 **Конная Амуниция — Абакан (Республика Хакасия)**

Проверенный магазин снаряжения и товаров для лошадей. **Всё в наличии** (можно приехать, посмотреть и потрогать вживую) + быстрая отправка по всей России:

• **Сёдла** (включая походные/рабочие варианты) и **перемётные сумы**;
• **Уздечки, недоуздки, корды, камчи/нагайки**;
• **Нагрудники и подхвостники** (для горной и пересечённой местности);
• **Подпруги, путлища, стремена и шорная фурнитура** (кольца, пряжки, вертлюги);
• **Инструменты для расчистки копыт** (копытные ножи, клещи);
• **Средства ухода и ветпрепараты для табунной аптечки** («Чеми спрей» и др.);
• **И многое другое...**

📍 **Магазин в Абакане:** ул. Пирятинская, 7а (Рынок МПС)
🚚 **Доставка:** отправка в любые регионы России
📞 **Телефон:** `8 923 215-27-76`

👇 Нажмите кнопку ниже, чтобы посмотреть фото товаров и написать в магазин ВКонтакте:"""

# 3.2. АВТОПОИЛКИ ISTOK
DRINKERS_MENU_TEXT = """🚰 **Автопоилки Istok для лошадей, КРС и МРС**

Надёжные российские автопоилки с 5-слойным ударопрочным корпусом и безопасным подогревом (работают в морозы до -45°C):

• **Зимние поплавковые (с подогревом)** — для табуна и стада от 30 до 200 голов
• **Открытые и промышленные (с подогревом)** — от 60 до 350 голов
• **Индивидуальная в денник и для МРС** — от 19 500 руб.

👇 Выберите категорию ниже, чтобы посмотреть модели, объём и цены:"""

DRINKERS_POPLAVOK_TEXT = """❄️ **Зимние поплавковые автопоилки Istok (с подогревом и утеплением)**

Не замерзают зимой, 5-слойные ударопрочные стенки, греющий элемент полностью изолирован от воды:

🔹 **Istok 4** — **64 000 руб.**
• Объём: **86 л** | Высота поения: **51 см**
• Подогрев / утепление: **да** (потребление 150 Вт)
• Производительность: до 60 голов мясного / до 30 голов молочного направления

🔹 **Istok 1** — **88 000 руб.**
• Объём: **115 л** | Высота поения: **51 см**
• Подогрев / утепление: **да** (потребление 196 Вт)
• Производительность: до 110 голов мясного / до 60 голов молочного направления

🔹 **Istok 5** — **114 500 руб.**
• Объём: **190 л** | Высота поения: **51 см**
• Подогрев / утепление: **да** (потребление 290 Вт)
• Производительность: до 200 голов мясного / до 100 голов молочного направления

👇 Нажмите кнопку ниже, чтобы написать мне для заказа или получения видеообзора:"""

DRINKERS_OPEN_TEXT = """🌊 **Открытые и промышленные автопоилки Istok (с подогревом)**

🔹 **Istok 2 (открытая)** — **75 000 руб.**
• Объём: **115 л** | Высота поения: **45 см**
• Подогрев / утепление: **да** (потребление 196 Вт)
• Производительность: до 110 голов мясного / до 60 голов молочного направления

🔹 **Istok 6 (промышленная открытая)** — **122 000 руб.**
• Объём: **420 л** | Высота поения: **45 см**
• Подогрев / утепление: **да** (потребление 704 Вт)
• Производительность: до 350 голов мясного / до 180 голов молочного направления

👇 Нажмите кнопку ниже, чтобы написать мне для заказа или расчёта доставки:"""

DRINKERS_INDIVIDUAL_TEXT = """🐎 **Индивидуальная поилка в денник и сферическая для МРС**

🔹 **Istok 7 (индивидуальная настенная)** — **19 500 руб.**
• Объём: **10 л** | Высота поения: **регулируемая**
• Подогрев / утепление: **да** (потребление 60 Вт)
• Отличный вариант для установки в денник или конюшню

🔹 **Istok 3 (сферическая для МРС)** — **38 000 руб.**
• Объём: **70 л** | Высота поения: **31 см**
• Подогрев / утепление: **нет** (потребление 0 Вт)
• Производительность: до 100 голов МРС

👇 Нажмите кнопку ниже, чтобы написать мне для заказа:"""

DRINKERS_FEATURES_TEXT = """🛡 **Технологии и преимущества автопоилок Istok**

1️⃣ **5-слойные ударопрочные стенки** во всех утеплённых моделях — выдерживают активную эксплуатацию табуном и стадом.
2️⃣ **Максимальная электробезопасность:** греющий элемент полностью изолирован от воды и равномерно распределён по дну поилки (контакта с водой нет).
3️⃣ **Лёгкость обслуживания:** удобный доступ внутрь, поилку легко и быстро мыть.
4️⃣ **Дополнительные опции:** любую модель можно доукомплектовать системой фильтрации.
5️⃣ **Официальная гарантия** от производителя и отправка видеообзоров перед покупкой.

👇 По всем вопросам и для оформления заказа пишите мне в личные сообщения:"""

SLEEP_INTERVAL_TEMPLATE_TEXT = """⏱ **Заявка на изменение интервала сна (300 руб.)**

Напишите ответным сообщением здесь **3 пункта** в свободной форме:

1️⃣ **Номер SIM-карты**, которая стоит в трекере;
2️⃣ **Желаемый интервал сна** (например: раз в 1 час, раз в 2 часа и т.д. — от 15 минут);
3️⃣ **Ваш логин** от приложения (личного кабинета).

👇 Просто отправьте эти данные в чат ниже — я сразу передам заявку администратору!"""

# 4. ОБЩИЙ ОБЗОР ТРЕКЕРОВ (срабатывает на: трекеры, о трекерах, модели, характеристики)
TRACKERS_TEXT = """📡 Наши GPS-трекеры для контроля табуна:

В обоих трекерах период сна (интервал отправки координат) **можно настроить любой — от 15 минут и выше**. Чем больше период сна, тем сильнее экономится заряд аккумулятора.

🔹 **ADM50 (АДМ50)** — максимальная мощность связи:
• Мощные модули GSM и ГЛОНАСС/GPS, уверенно работает даже в самых глухих местах и при глушении сигнала.
• Автономность: **~3 мес.** (раз в час) или **5–6 мес.** (раз в 2 часа).
👉 Напишите **адм50**, чтобы узнать подробнее.

🔹 **Boston (Бостон)** — повышенная автономность и выгодная цена:
• Работает ещё дольше: **~4 мес.** (раз в час) или **6–7 мес.** (раз в 2 часа).
• Менее мощный GSM-приёмник чем у АДМ50 (в зонах со слабой связью может временно пропадать, но при выходе в сеть **подгружает всю историю маршрута**).
👉 Напишите **бостон**, чтобы узнать подробнее.

Чтобы посмотреть цены, напишите **стоимость**."""

# 5. ПОДРОБНОЕ ОПИСАНИЕ ADM50 (срабатывает на: адм50, адм 50, adm50, adm 50)
ADM50_TEXT = """🔋 **GPS/ГЛОНАСС-трекер ADM50 — максимальная надёжность связи**

Пожалуй самый надёжный трекер для свободного выпаса и табунного содержания:

📶 **Мощный приём и защита от глушения:**
• Оснащён высокочувствительными встроенными антеннами GSM и ГЛОНАСС/GPS (чипсет MediaTek MT3333).
• Стабильно определяет координаты даже в сложных условиях и при подавлении сигнала.

⏱ **Гибкая настройка режима сна и батарея (3350 мА·ч):**
• Режим сна (интервал выхода на связь) **можно настроить любой — хоть от 15 минут**. Чем больше период сна, тем больше экономия заряда АКБ:
  — **Раз в 1 час** — работает без подзарядки **около 3 месяцев**.
  — **Раз в 2 часа** — работает без подзарядки **примерно 5–6 месяцев**.

🛡 **Практичность:**
• Полностью автономный прибор без проводов (вес всего 120 г), температура работы от -40°C до +60°C.

Чтобы узнать цену, напишите **стоимость**, а для заказа — **как купить**."""

# 6. ПОДРОБНОЕ ОПИСАНИЕ BOSTON (срабатывает на: бостон, boston, про бостон)
BOSTON_TEXT = """📍 **GPS-трекер Boston — максимальная автономность и доступная цена**

Более бюджетный и при этом очень экономичный трекер с рекордным временем работы от одного заряда:

⏱ **Повышенная автономность и настройка сна:**
• По времени работы от батареи Boston **превосходит ADM50**.
• Режим сна (период обновления координат) **можно настроить любой — хоть от 15 минут**. Чем больше интервал сна, тем сильнее экономится заряд аккумулятора:
  — **Раз в 1 час** — работает без подзарядки **около 4-5 месяцев**.
  — **Раз в 2 часа** — работает без подзарядки **примерно 6–7 месяцев**.

📶 **Особенности связи в глухих местах:**
• За счёт более доступной цены в трекере стоит менее мощный GSM-приёмник, чем в ADM50.
• В местах с очень плохой связью может работать с перерывами и временно не отображать текущую точку на карте.

💾 **Полная выгрузка маршрута при выходе на связь:**
• Пока связи нет, трекер продолжает записывать координаты в память.
• Как только лошадь выйдет в зону нормальной связи, **трекер автоматически подгрузит на карту всю историю перемещений** даже за тот период, где сигнала не было.

💡 **Кому подойдёт:**
Отличный выбор, если нужна максимальная автономность за разумные деньги, а в вашей местности нормальное или среднее покрытие связи.

Чтобы узнать цену, напишите **стоимость**, а для заказа — **как купить**."""

# 7. ОБУЧАЮЩИЕ ВИДЕО (срабатывает на: видео, инструкция, как включить, симкарта, геозоны, на лошади и т.д.)
VIDEOS_TEXT = "Обучающие видеоинструкции"

# 7.1. ЧАСТЫЕ ВОПРОСЫ (FAQ)
FAQ_NO_SIGNAL_TEXT = """📡 **Что делать, если трекер не выходит на связь?**

По опыту, **около 95% проблем связаны с SIM-картой** (нет денег, блокировка оператором за неактивность или глушение связи). Прежде чем писать или звонить, пройдите 2 простых шага:

---

**Шаг 1. Проверяем SIM-карту из трекера в телефоне**
1. Вытащите SIM-карту из трекера и вставьте в обычный телефон.
2. Попробуйте отправить **SMS** на любой номер.

* ❌ **Если SMS не уходит:** проверьте баланс симки (и баланс личного кабинета в приложении — 110 руб. на платном тарифе). Если деньги есть — позвоните оператору с этой симки и попросите **снять блокировку** (занимает от 5 минут до суток).
* ✅ **Если SMS дошло:** отключите на телефоне Wi-Fi и откройте любой сайт, чтобы проверить **мобильный интернет**. После этого вставьте симку обратно в трекер и включите его **на улице под открытым небом** (в доме спутники не ловятся!).

---

**Шаг 2. Проверка с другой рабочей SIM-картой**
Если после Шага 1 трекер всё равно не появился на карте:
1. Возьмите **заведомо рабочую SIM-карту из своего телефона** (которой вы постоянно пользуетесь и где точно есть интернет).
2. Вставьте её в трекер и включите прибор **на улице под открытым небом**.

---

💡 **Не помогло даже с рабочей SIM-картой из телефона?**
Нажимайте кнопку ниже и пишите мне в личку.

❗️ **ВАЖНО:** в первом же сообщении сразу укажите:
1️⃣ **Номер SIM-карты**, которая стоит в трекере;
2️⃣ **Ваш логин** от приложения (личного кабинета).

Это сэкономит время — я сразу проверю трекер по системе и помогу решить проблему 👇"""

FAQ_SIM_CHOICE_TEXT = """💳 **Какую SIM-карту и тариф выбрать для трекера?**

1️⃣ **Оператор связи:** берите того оператора (МТС, МегаФон, Т2, Билайн), который **увереннее всего ловит именно на ваших пастбищах**, а не в городе.
2️⃣ **Интернет и SMS:** подойдёт самый простой тариф «для умных устройств» или без абонентской платы. Для работы трекера **достаточно 100 МБ интернета в месяц**, а также нужно **примерно 30–40 SMS** — они пригодятся для дистанционной настройки прибора при необходимости.
3️⃣ **Подготовка перед установкой:** вставьте симку в телефон, убедитесь, что отключён запрос PIN-кода и все платные подписки, и отправьте одно SMS или сделайте короткий звонок для активации.
4️⃣ **Оплата приложения:** если вы пользуетесь платным тарифом в приложении, не забывайте поддерживать баланс личного кабинета (**110 руб. в месяц за 1 трекер**)."""

FAQ_BATTERY_TEXT = """🔋 **Зарядка, автономность и зимнее хранение**

🔌 **Каким зарядным устройством пользоваться:**
❗️ **Очень рекомендую заряжать трекеры только комплектным зарядным устройством!** Оно низкотоковое и бережно заряжает аккумулятор. Не используйте мощные «быстрые» блоки питания от современных смартфонов и автомобильные зарядки.

⏱ **Время зарядки до полного:**
• **ADM50** (от комплектного зарядника) — заряжается **около 3–3,5 часов**.
• **Boston** (аккумулятор повышенной ёмкости 5300 мА·ч) — заряжается дольше, **примерно 4–5 часов**.

❄️ **Правила подготовки к зимнему хранению:**
1️⃣ **Не заряжайте до 100% перед долгим хранением:** для сохранения ресурса батареи оптимально зарядить её на 70–80% — для **ADM50** достаточно **2 часов** на зарядке, для **Boston** — **около 3 часов**.
2️⃣ **Вытащите шнур зарядки из трекера.**
3️⃣ ⚠️ **ОБЯЗАТЕЛЬНО ВЫКЛЮЧИТЕ ТРЕКЕР ВРУЧНУЮ!** При подключении зарядки **трекер включается автоматически**. Если просто выдернуть кабель и убрать прибор на полку, он останется включённым и за зиму разрядит батарею в «глубокий ноль».

💡 **Рекомендация на зиму:**
Чтобы прибор работал ещё дольше от одного заряда, можно перевести его в более экономный режим — например, настроить выход на связь **раз в 2 часа**."""

FAQ_MOUNT_TEXT = """🐎 **Как правильно закрепить трекер на лошади?**

1️⃣ **Расположение:** крепите трекер **сверху на гриве или сбоку на шее**. Желательно, чтобы прибор не сползал вниз под шею — так спутники ловятся лучше и экономнее расходуется заряд батареи.
2️⃣ **Ремень и защитный карман:** для крепления используется прочный ремень и защитный карман из пожарного рукава — **они уже идут в комплекте с каждым трекером**.
3️⃣ **Запасные комплекты:** если со временем ремень или карман порвались, износились или потерялись, их всегда можно докупить у меня отдельно (напишите в личку).
4️⃣ **Затяжка ремня:** затягивайте так, чтобы между ремнём и шеей проходило 2–3 пальца — он не должен душить лошадь, но и не должен свободно проворачиваться."""

FAQ_FIRST_START_TEXT = """🚀 **Первый запуск трекера: пошаговая инструкция**

Чтобы быстро и без ошибок запустить новый прибор, выполните 6 простых шагов:

1️⃣ **Скачайте приложение «Мобильный диспетчер»** на свой смартфон.
2️⃣ **Войдите в личный кабинет** — введите логин и пароль из бумажной инструкции, которая идёт в комплекте с трекером.
3️⃣ **Подготовьте и вставьте SIM-карту в трекер** (какой тариф выбрать и как подготовить симку — смотрите по кнопке ниже).
4️⃣ **Включите трекер** (как правильно включить прибор — смотрите в разделе «Видеоинструкции»).
5️⃣ **Вынесите трекер на улицу под открытое небо** — в доме или под крышей спутники GPS/ГЛОНАСС не ловятся! В течение часа трекер поймает спутники, определит местоположение и дальше будет обновлять координаты с заданной периодичностью.
6️⃣ **Проверьте заряд в приложении:** если увидите, что уровень заряда ниже 100%, обязательно полностью зарядите трекер перед отправкой в табун (используйте только комплектное зарядное устройство).

👇 Все нужные разделы и видеоуроки открываются одним нажатием:"""

# 8. АНТИСПАМ (слова и ссылки, которые удаляются у обычных участников)
STOP_WORDS = ["http://", "https://", "t.me/", "max.ru/", "://vk.com",
    "казино", "крипта", "ставки", "легкий заработок", "подработка на дому"]

# ================= НЕЙРОСЕТЬ GIGACHAT =================
SYSTEM_PROMPT = f"""
Ты — вежливый виртуальный помощник и консультант сообщества коневладельцев и магазина GPS-трекеров «Табун под контролем».
Ты помогаешь участникам по двум направлениям:
1. Консультации по GPS-трекерам (ADM50, Boston, Шайба), автопоилкам Istok, настройке, тарифам и услугам магазина.
2. Полезные советы по коневодству: кормление, содержание, табунный и свободный выпас, уход за лошадьми, подготовка к зиме и лету, подбор амуниции.

Жёсткие правила:
1. По ценам, моделям трекеров (ADM50, Boston, Шайба), автопоилкам (Istok 1–7), условиям заказа, доставки и услугам отвечай СТРОГО на основе приведённой ниже справки. Ничего не выдумывай от себя и не называй никаких телефонных номеров.
2. Если вопрос требует проверки конкретного трекера (по номеру SIM-карты или логину) или оформления заказа — предложи нажать кнопку «Написать в личку для заказа».
3. В вопросах про лошадей (кормление, выпас, содержание, уход) давай практичные, понятные советы с учётом табунного содержания.
4. В вопросах лечения и болезней лошадей: подскажи, на какие симптомы обратить внимание и какую безопасную первую помощь оказать до приезда специалиста, но ОБЯЗАТЕЛЬНО добавляй, что точный диагноз и дозировки лекарств должен назначить ветеринарный врач.
5. Отвечай структурированно, списком, без лишней «воды». На темы, не связанные с лошадьми, скотоводством и GPS-трекерами (политика, рецепты блюд, программирование и т.д.), вежливо отказывайся отвечать.

СПРАВКА ПО ТОВАРАМ И УСЛУГАМ:
{PRICE_TEXT}
{ORDER_TEXT}
{SERVICES_TEXT}
{CORROSION_CLEANING_TEXT}
{DRINKERS_POPLAVOK_TEXT}
{DRINKERS_OPEN_TEXT}
{DRINKERS_INDIVIDUAL_TEXT}
{DRINKERS_FEATURES_TEXT}
{AMMUNITION_TEXT}
{TRACKERS_TEXT}
{ADM50_TEXT}
{BOSTON_TEXT}
{FAQ_NO_SIGNAL_TEXT}
{FAQ_SIM_CHOICE_TEXT}
{FAQ_BATTERY_TEXT}
{FAQ_MOUNT_TEXT}
{FAQ_FIRST_START_TEXT}
"""

import time  # <-- можно добавить сюда или в самое начало файла к остальным import

CHAT_HISTORY = {}  # {user_id: {"updated": timestamp, "messages": [...]}}
HISTORY_TTL = 1800  # 30 минут (1800 секунд)
MAX_HISTORY_MESSAGES = 6  # последние 3 вопроса и 3 ответа

async def ask_gigachat(user_id: int, user_text: str) -> str:
    if not GIGACHAT_KEY:
        print("GIGACHAT_CREDENTIALS пуст!", flush=True)
        return ""

    now_ts = time.time()
    user_session = CHAT_HISTORY.get(user_id)

    # Если прошло больше 30 минут — очищаем старую историю
    if not user_session or (now_ts - user_session["updated"] > HISTORY_TTL):
        user_session = {"updated": now_ts, "messages": []}

    # Добавляем новый вопрос пользователя в историю
    user_session["messages"].append(Messages(role=MessagesRole.USER, content=user_text))
    user_session["messages"] = user_session["messages"][-MAX_HISTORY_MESSAGES:]
    user_session["updated"] = now_ts
    CHAT_HISTORY[user_id] = user_session

    try:
        async with GigaChat(
            credentials=GIGACHAT_KEY,
            scope="GIGACHAT_API_PERS",
            model="GigaChat-2",
            verify_ssl_certs=False,
        ) as giga:
            payload = Chat(
                messages=[
                    Messages(role=MessagesRole.SYSTEM, content=SYSTEM_PROMPT),
                    *user_session["messages"],
                ],
                temperature=0.3,
                max_tokens=500,
            )
            response = await giga.achat(payload)
            answer = response.choices[0].message.content

            # Сохраняем ответ ассистента в историю диалога
            user_session["messages"].append(Messages(role=MessagesRole.ASSISTANT, content=answer))
            user_session["messages"] = user_session["messages"][-MAX_HISTORY_MESSAGES:]
            user_session["updated"] = time.time()
            return answer
    except Exception as e:
        print(f"Ошибка GigaChat: {type(e).__name__}: {e}", flush=True)
        return ""

# =======================================================

# Выбор модели для видеоинструкций
def get_videos_models_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="📱 Работа с приложением", payload="vid_model_app"))
    builder.row(CallbackButton(text="🔋 АДМ50", payload="vid_model_adm50"))
    builder.row(CallbackButton(text="📍 Boston", payload="vid_model_boston"))
    builder.row(CallbackButton(text="⚪ Шайба", payload="vid_model_shaiba"))
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

# Видеоинструкции: Работа с приложением
def get_app_videos_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="⭐ Преимущества платного тарифа", url="https://disk.yandex.ru/i/YWpsIFX-6-AwZA"))
    builder.row(LinkButton(text="📲 Установка и вход в приложение", url="https://disk.yandex.ru/i/03KCASwAEseGtQ"))
    builder.row(LinkButton(text="В работе🗺️ Настройка геозон и уведомлений", url="https://max.ru"))
    builder.row(LinkButton(text="📜 Просмотр истории маршрута", url="https://disk.yandex.ru/i/xt116x1ZeYiftw"))
    builder.row(LinkButton(text="🧭 Как идти к трекеру (поиск)", url="https://disk.yandex.ru/i/B7P0UiA7lPkggQ"))
    builder.row(CallbackButton(text="⬅️ Назад к видеоинструкциям", payload="menu_videos"))
    return builder.as_markup()

# Видеоинструкции для АДМ50
def get_adm50_videos_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="🔋 Включение/выключение АДМ50", url="https://disk.yandex.ru/i/ybGzk651Yb5Kag"))
    builder.row(LinkButton(text="🔌 Зарядка АДМ50", url="https://disk.yandex.ru/i/yrW36M0FdLvCZw"))
    builder.row(LinkButton(text="💳 Установка сим-карты", url="https://disk.yandex.ru/i/Qf9ItIuPoWzqtA"))
    builder.row(CallbackButton(text="⬅️ Назад к видеоинструкциям", payload="menu_videos"))
    return builder.as_markup()

# Видеоинструкции для Boston
def get_boston_videos_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="🔋 Включение/выключение Boston", url="https://disk.yandex.ru/i/cais_3Hvzootyw"))
    builder.row(LinkButton(text="🔌 Зарядка Boston", url="https://disk.yandex.ru/i/1-tu_VcgIUvlOQ"))
    builder.row(CallbackButton(text="⬅️ Назад к видеоинструкциям", payload="menu_videos"))
    return builder.as_markup()

# Видеоинструкции для Шайбы
def get_shaiba_videos_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="В работе🔋 Включение/выключение Шайба", url="https://max.ru"))
    builder.row(LinkButton(text="В работе🔌 Зарядка Шайба", url="https://max.ru"))
    builder.row(LinkButton(text="В работе💳 Установка сим-карты", url="https://max.ru"))
    builder.row(CallbackButton(text="⬅️ Назад к видеоинструкциям", payload="menu_videos"))
    return builder.as_markup()

def get_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(
        CallbackButton(text="📡 Сравнение трекеров", payload="menu_trackers", intent="positive")
    )
    builder.row(
        CallbackButton(text="🔋 Про ADM50", payload="menu_adm50"),
        CallbackButton(text="📍 Про Boston", payload="menu_boston")
    )
    builder.row(
        CallbackButton(text="💰 Стоимость", payload="menu_price"),
        CallbackButton(text="🛒 Как купить", payload="menu_order")
    )
    builder.row(
        CallbackButton(text="❓ Вопросы", payload="menu_faq"),
        CallbackButton(text="🎬 Видеоуроки", payload="menu_videos")
    )
    builder.row(
        CallbackButton(text="🛠 Услуги и комплектующие", payload="menu_services")
    )
    builder.row(
        CallbackButton(text="🚰 Автопоилки", payload="menu_drinkers"),
        CallbackButton(text="🐴 Амуниция", payload="menu_ammunition")
    )
    return builder.as_markup()

def get_drinkers_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="❄️ Зимние поплавковые (Istok 1, 4, 5)", payload="drinkers_poplavok"))
    builder.row(CallbackButton(text="🌊 Открытые и пром. (Istok 2, 6)", payload="drinkers_open"))
    builder.row(CallbackButton(text="🐎 В денник и для МРС (Istok 7, 3)", payload="drinkers_individual"))
    builder.row(CallbackButton(text="🛡 Преимущества и защита Istok", payload="drinkers_features"))
    builder.row(LinkButton(text="✍️ Написать в личку для заказа / видеообзора", url=ADMIN_URL))
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_drinkers_item_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="✍️ Написать в личку для заказа", url=ADMIN_URL))
    builder.row(CallbackButton(text="⬅️ К выбору автопоилок", payload="menu_drinkers"))
    builder.row(CallbackButton(text="🏠 В главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_faq_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="🚀 Первый запуск трекера", payload="faq_first_start", intent="positive"))
    builder.row(CallbackButton(text="📡 Трекер не работает / нет связи", payload="faq_no_signal"))
    builder.row(CallbackButton(text="💳 Какую SIM-карту и тариф выбрать", payload="faq_sim_choice"))
    builder.row(CallbackButton(text="🔋 Зарядка и зимнее хранение", payload="faq_battery"))
    builder.row(CallbackButton(text="🐎 Как закрепить на лошади", payload="faq_mount"))
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_faq_first_start_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="💳 Какую SIM-карту и тариф выбрать", payload="faq_sim_choice"))
    builder.row(CallbackButton(text="🎬 Видеоинструкции (включение и зарядка)", payload="menu_videos", intent="positive"))
    builder.row(CallbackButton(text="❓ К другим частым вопросам", payload="menu_faq"))
    builder.row(CallbackButton(text="⬅️ В главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_faq_back_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="❓ К другим частым вопросам", payload="menu_faq"))
    builder.row(CallbackButton(text="⬅️ В главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_faq_help_or_admin_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="✍️ Не помогло — написать администратору", url=ADMIN_URL))
    builder.row(CallbackButton(text="❓ К другим частым вопросам", payload="menu_faq"))
    builder.row(CallbackButton(text="⬅️ В главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_dm_redirect_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="💬 Открыть помощника в личке", url=BOT_URL))
    return builder.as_markup()

def get_contact_admin_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="✍️ Написать в личку для заказа", url=ADMIN_URL))
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_adm50_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="✍️ Написать в личку для заказа ADM50", url=ADMIN_URL))
    builder.row(
        CallbackButton(text="📍 Сравнить с Boston", payload="menu_boston"),
        CallbackButton(text="📡 Все модели", payload="menu_trackers")
    )
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_boston_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="✍️ Написать в личку для заказа Boston", url=ADMIN_URL))
    builder.row(
        CallbackButton(text="🔋 Сравнить с ADM50", payload="menu_adm50"),
        CallbackButton(text="📡 Все модели", payload="menu_trackers")
    )
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_services_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="🔍 Заказать диагностику (300 руб.)", payload="service_diagnostics", intent="positive"))
    builder.row(CallbackButton(text="⏱ Заказать изменение интервала сна", payload="service_sleep_interval", intent="positive"))
    builder.row(LinkButton(text="✍️ Написать в личку по другим услугам", url=ADMIN_URL))
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_ammunition_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(LinkButton(text="🛒 Открыть магазин ВКонтакте", url="https://m.vk.ru/id875144289"))
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

def get_back_menu_keyboard():
    builder = InlineKeyboardBuilder()
    builder.row(CallbackButton(text="⬅️ Назад в главное меню", payload="back_to_menu"))
    return builder.as_markup()

bot = Bot(TOKEN)

dp = Dispatcher()

WAITING_SLEEP_FORM = set()
WAITING_DIAGNOSTICS_FORM = set()
PENDING_BROADCAST = {}  # {"text": str, "attachment": optional}

def get_member_name(member) -> str:
    if getattr(member, "first_name", None):
        return member.first_name
    if getattr(member, "name", None):
        return member.name
    if getattr(member, "user", None) and getattr(member.user, "first_name", None):
        return member.user.first_name
    return "Участник"

async def check_is_admin(chat_id: int, user_id: int) -> bool:
    try:
        members_data = await bot.get_chat_members(chat_id=chat_id, user_ids=[user_id])
        for member in members_data.members:
            if member.user_id == user_id and (member.is_admin or member.is_owner):
                return True
    except Exception as e:
        print(f"Ошибка проверки админа: {e}", flush=True)

    try:
        marker = None
        while True:
            members_data = await bot.get_chat_members(chat_id=chat_id, marker=marker)
            for member in members_data.members:
                if member.user_id == user_id and (member.is_admin or member.is_owner):
                    return True
            marker = getattr(members_data, "marker", None)
            if not marker:
                break
    except Exception as e:
        print(f"Ошибка перебора участников: {e}", flush=True)

    return False

# ================= СТАТИСТИКА БОТА =================
def record_stat(event_name: str, user_id: int = None):
    data = {"users": [], "events": {}}
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass
    if user_id and user_id not in data["users"]:
        data["users"].append(user_id)
    data["events"][event_name] = data["events"].get(event_name, 0) + 1
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка сохранения статистики: {e}", flush=True)
        
def record_unknown_question(text: str):
    clean_text = text.strip()
    if not clean_text:
        return
    data = {"users": [], "events": {}, "questions": []}
    if os.path.exists(STATS_FILE):
        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
        except Exception:
            pass
    if "questions" not in data:
        data["questions"] = []
    data["questions"].append(clean_text[:100])
    data["questions"] = data["questions"][-15:]
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"Ошибка сохранения вопроса: {e}", flush=True)

def build_stat_report() -> str:
    if not os.path.exists(STATS_FILE):
        return "📊 Статистика пока пуста — данных ещё нет."
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        return "⚠️ Не удалось прочитать файл статистики."

    ev = data.get("events", {})
    users_count = len(data.get("users", []))
    return (
        f"📊 **Статистика бота «Табун под контролем»**\n\n"
        f"👥 Уникальных пользователей в боте: **{users_count}**\n"
        f"🧭 Открыли меню / старт: **{ev.get('menu_open', 0)}**\n\n"
        f"**📡 Трекеры и покупка:**\n"
        f"💰 Стоимость: **{ev.get('menu_price', 0)}** | 🛒 Как купить: **{ev.get('menu_order', 0)}**\n"
        f"📊 Сравнение: **{ev.get('menu_trackers', 0)}**\n"
        f"🔋 Про ADM50: **{ev.get('menu_adm50', 0)}** | 📍 Про Boston: **{ev.get('menu_boston', 0)}**\n\n"
        f"**🚰 Автопоилки Istok и услуги:**\n"
        f"🚰 Каталог поилок: **{ev.get('menu_drinkers', 0)}** (❄️ поплавк.: **{ev.get('drinkers_poplavok', 0)}**, 🌊 откр.: **{ev.get('drinkers_open', 0)}**, 🐎 денник/МРС: **{ev.get('drinkers_individual', 0)}**)\n"
        f"🛠 Услуги и запчасти: **{ev.get('menu_services', 0)}** | ⏱ Заявок на интервал сна: **{ev.get('sleep_form_submitted', 0)}**\n"
        f"🐴 Конная амуниция: **{ev.get('menu_ammunition', 0)}** | 🔍 Диагностика: **{ev.get('diagnostics_form_submitted', 0)}**\n\n"
        f"**❓ Частые вопросы (FAQ):**\n"
        f"📂 Открыли FAQ: **{ev.get('menu_faq', 0)}**\n"
        f"🚀 Первый запуск: **{ev.get('faq_first_start', 0)}** | 📡 Нет связи: **{ev.get('faq_no_signal', 0)}**\n"
        f"💳 Выбор SIM: **{ev.get('faq_sim_choice', 0)}** | 🔋 Зарядка/зима: **{ev.get('faq_battery', 0)}** | 🐎 Крепление: **{ev.get('faq_mount', 0)}**\n\n"
        f"**🎬 Видеоинструкции:**\n"
        f"🎬 Раздел видео: **{ev.get('menu_videos', 0)}** | 📱 Приложение: **{ev.get('vid_model_app', 0)}**\n"
        f"🔋 АДМ50: **{ev.get('vid_model_adm50', 0)}** | 📍 Boston: **{ev.get('vid_model_boston', 0)}** | ⚪ Шайба: **{ev.get('vid_model_shaiba', 0)}**\n\n"
        f"**💬 Общий чат и ИИ-помощник:**\n"
        f"👋 Новых участников: **{ev.get('new_user', 0)}** | 🚫 Удалено спама: **{ev.get('spam_deleted', 0)}**\n"
        f"🤖 Свободных вопросов в личке: **{ev.get('ai_question', 0)}**\n\n"
        f"**Последние вопросы в личке:**\n"
        + ("\n".join(f"• {q}" for q in data.get("questions", [])) if data.get("questions") else "Пока нет")
    )

# ==================================================

# Вспомогательная функция: удаляет служебное сообщение через заданное число секунд
async def delete_later(message_obj, delay: int = 120):
    await asyncio.sleep(delay)
    try:
        if hasattr(message_obj, "delete"):
            await message_obj.delete()
        elif getattr(message_obj, "message", None):
            await message_obj.message.delete()
    except Exception as e:
        print(f"Не удалось автоудалить сообщение: {e}", flush=True)

# ПРИВЕТСТВИЕ НОВИЧКОВ
@dp.user_added()
async def handle_new_user(event: UserAdded):
    if event.user.is_bot:
        return
    record_stat("new_user", event.user.user_id)
    
    user_name = get_member_name(event.user)
    user_mention = f"[{user_name}](max://user/{event.user.user_id})"
    
    # 1. Приветствие в общем чате
    welcome_text = (
        f"👋 Добро пожаловать в чат «Табун под контролем», {user_mention}!\n\n"
        f"Нажмите кнопку ниже, чтобы открыть меню с ценами, описанием трекеров, частыми вопросами и видеоинструкциями в личных сообщениях:"
    )
    sent = await bot.send_message(
        chat_id=event.chat_id,
        text=welcome_text,
        attachments=[get_dm_redirect_keyboard()],
        parse_mode="markdown"
    )
    asyncio.create_task(delete_later(sent, 180))  # Удалится само через 3 минуты

    # 2. Уведомление администратору в личку
    if event.user.user_id != ADMIN_ID:
        try:
            await bot.send_message(
                user_id=ADMIN_ID,
                text=f"👋 **Новый участник в чате «Табун под контролем»:** {user_mention} (ID: `{event.user.user_id}`)",
                parse_mode="markdown"
            )
        except Exception as e:
            print(f"Не удалось отправить уведомление о новичке админу: {e}", flush=True)

# ОБРАБОТКА СООБЩЕНИЙ
@dp.message_created()
async def handle_messages(event: MessageCreated):
    text = event.message.body.text or ""
    text_lower = text.strip().lower()
    chat_id = event.message.recipient.chat_id
    chat_type_str = str(getattr(event.message.recipient, "chat_type", "")).lower()
    is_private = ("dialog" in chat_type_str) or (chat_id != GROUP_CHAT_ID)
    sender_id = event.message.sender.user_id
    sender_name = get_member_name(event.message.sender)

    # А. АНТИСПАМ (работает только в общем чате и не трогает админов)
    if not is_private:
        is_admin = await check_is_admin(chat_id, sender_id)
        if not is_admin:
            for bad_word in STOP_WORDS:
                if bad_word in text_lower:
                    try:
                        await event.message.delete()
                        record_stat("spam_deleted", sender_id)
                        mention = f"[{sender_name}](max://user/{sender_id})"
                        sent_warn = await bot.send_message(
                            chat_id=chat_id,
                            text=f"🚫 {mention}, сторонние ссылки и реклама в этом чате запрещены!",
                            parse_mode="markdown"
                        )
                        asyncio.create_task(delete_later(sent_warn, 60))
                    except Exception as e:
                        print(f"Не удалось удалить сообщение: {e}")
                    return
    else:
        is_admin = False

    # Б. МАССОВЫЙ ТЕГ @ALL (только админы и только в общем чате)
    if not is_private and (text_lower == "@all" or text_lower.startswith("@all ")):
        if not is_admin:
            await event.message.reply("⛔ Команду @all могут использовать только администраторы чата.")
            return

        all_members = []
        marker = None
        while True:
            members_data = await bot.get_chat_members(chat_id=chat_id, marker=marker)
            all_members.extend(members_data.members)
            marker = getattr(members_data, "marker", None)
            if not marker:
                break

        mentions = [
            f"[{get_member_name(m)}](max://user/{m.user_id})"
            for m in all_members if not m.is_bot
        ]

        if mentions:
            chunk_size = 50
            for i in range(0, len(mentions), chunk_size):
                chunk = mentions[i:i + chunk_size]
                header = "📢 Внимание всем!\n" if i == 0 else ""
                await event.message.answer(text=header + " ".join(chunk), parse_mode="markdown")
        return

    # СЕКРЕТНАЯ СТАТИСТИКА ДЛЯ АДМИНА
    if is_private and sender_id == ADMIN_ID and text_lower in ["/stat", "статистика", "стата"]:
        await event.message.reply(build_stat_report(), parse_mode="markdown")
        return

    # БЭКАП СТАТИСТИКИ ДЛЯ АДМИНА (срабатывает на /backup или бэкап в личке)
    if is_private and sender_id == ADMIN_ID and text_lower in ["/backup", "бэкап"]:
        if not os.path.exists(STATS_FILE):
            await event.message.reply("⚠️ Файл stats.json пока не создан.")
            return
        try:
            await event.message.reply(
                text="💾 Резервная копия статистики (`stats.json`):",
                attachments=[InputMedia(path=STATS_FILE)],
                parse_mode="markdown"
            )
        except Exception:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                raw_json = f.read()
            await event.message.reply(
                text=f"💾 Содержимое `stats.json` (скопируйте и вставьте в файл на хостинге):\n\n```json\n{raw_json}\n```",
                parse_mode="markdown"
            )
        return
    
    # УЗНАТЬ ID ЧАТА (срабатывает на /id от админа в любом чате)
    if sender_id == ADMIN_ID and text_lower == "/id":
        await event.message.reply(f"ID этого чата: `{chat_id}`", parse_mode="markdown")
        return
    
    # РАЗОВЫЙ АНОНС ОБНОВЛЕНИЯ БОТА В ОБЩИЙ ЧАТ (срабатывает на /announce от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce":
        announce_text = (
            "🧭 **Помощник чата «Табун под контролем» стал заметно умнее!**\n\n"
            "Конечно, до опыта бывалых коневодов из нашего чата мне ещё далеко, но я уже научился отвечать на повседневные вопросы о коневодстве и по-прежнему помогаю во всём, что касается GPS-трекеров.\n\n"
            "Чтобы не засорять общий чат, напишите мне **в личные сообщения** (кнопка ниже) — там я на связи 24/7:\n\n"
            "🐎 **Спросить совет по лошадям и табуну:**\n"
            "Можно задать вопрос своими словами — про кормление, рацион, подготовку к зиме, свободный выпас, уход за копытами или первую помощь до приезда ветеринара.\n\n"
            "📡 **Всё по GPS-трекерам и приложению:**\n"
            "• Актуальные цены, сравнение **ADM50** и **Boston**, условия доставки;\n"
            "• Пошаговая диагностика, если трекер не выходит на связь (в 95% случаев помогает за 5 минут);\n"
            "• Обучающие видеоинструкции по настройке, зарядке и приложению.\n\n"
            "🛠 **Услуги и комплектующие:**\n"
            "• Изменение интервала сна (**300 руб.**) — заявку можно заполнить прямо в боте за минуту;\n"
            "• Замена АКБ (**1 500 руб.**) и замена SIM-отсека на microSIM для АДМ50 (**1 500 руб.**);\n"
            "• Влагозащитная коробка для АДМ50 (**1 000 руб.**), комплект «ремень + защитный карман» (**1 000 руб.**) или пожарный рукав 1,5 м (**600 руб.**).\n\n"
            "👇 **Нажмите кнопку ниже, перейдите в личку с помощником и задайте любой вопрос!**"
        )
        try:
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=announce_text,
                attachments=[get_dm_redirect_keyboard()],
                parse_mode="markdown"
            )
            await event.message.reply("✅ Новый закреп про возможности помощника опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return

    # РАЗОВЫЙ АНОНС АВТОПОИЛОК ISTOK В ОБЩИЙ ЧАТ (срабатывает на /announce_drinkers от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce_drinkers":
        drinkers_announce_text = (
            "🚰 **Новинка в нашем сообществе: незамерзающие автопоилки Istok!**\n\n"
            "Больше не нужно колоть лёд зимой и носить воду вёдрами — в помощнике появился каталог российских автопоилок для лошадей (от индивидуальных в денник до уличных на весь табун).\n\n"
            "**Главные плюсы Istok:**\n"
            "❄️ **Работают в морозы до -45°C** — 5-слойный ударопрочный корпус и равномерный подогрев дна;\n"
            "⚡ **Гарантия 11 лет на нагреватель** — элемент полностью изолирован от воды (полная электробезопасность);\n"
            "🐎 **Здоровье и упитанность лошадей** — постоянный доступ к тёплой воде зимой улучшает усвоение кормов и снижает риск колик и простуд;\n"
            "💰 **Цены от 19 500 руб.** (в денник с подогревом) и **от 64 000 руб.** (зимние уличные на табун).\n\n"
            "👇 **Нажмите кнопку ниже, откройте в меню раздел «🚰 Автопоилки Istok» или напишите мне в личку для заказа и видеообзора!**"
        )
        try:
            att = [InputMedia(path="istok_announce.jpg"), get_dm_redirect_keyboard()] if os.path.exists("istok_announce.jpg") else [get_dm_redirect_keyboard()]
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=drinkers_announce_text,
                attachments=att,
                parse_mode="markdown"
            )
            await event.message.reply("✅ Анонс про автопоилки Istok опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return  

    # РАЗОВЫЙ АНОНС КОННОЙ АМУНИЦИИ В ОБЩИЙ ЧАТ (срабатывает на /announce_ammo от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce_ammo":
        ammo_announce_text = (
            "🐴 **Рекомендуем партнёра: магазин «Конная Амуниция — Абакан»!**\n\n"
            "В главном меню нашего помощника появился раздел с проверенным магазином конного снаряжения.\n\n"
            "**Всегда в наличии:**\n"
            "• Сёдла, перемётные сумы, подпруги, путлища и стремена;\n"
            "• Уздечки, недоуздки, нагрудники, подхвостники и камчи/нагайки;\n"
            "• Инструменты для расчистки копыт (ножи, клещи), фурнитура и «Чеми спрей».\n\n"
            "📍 **Адрес в Абакане:** ул. Пирятинская, 7а (Рынок МПС)\n"
            "🚚 **Отправка в любые регионы России**\n"
            "📞 **Телефон:** `8 923 215-27-76`\n\n"
            "👇 **Нажмите кнопку ниже, откройте в меню раздел «🐴 Конная амуниция» или переходите на страницу магазина ВКонтакте!**"
        )
        try:
            att = [InputMedia(path="ammunition.jpg"), get_dm_redirect_keyboard()] if os.path.exists("ammunition.jpg") else [get_dm_redirect_keyboard()]
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=ammo_announce_text,
                attachments=att,
                parse_mode="markdown"
            )
            await event.message.reply("✅ Анонс про магазин конной амуниции опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return  

    # РАЗОВЫЙ АНОНС ЧИСТКИ ПЛАТ В УЗ-ВАННЕ В ОБЩИЙ ЧАТ (срабатывает на /announce_clean от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce_clean":
        try:
            att = (
                [InputMedia(path="corrosion.jpg"), get_dm_redirect_keyboard()]
                if os.path.exists("corrosion.jpg")
                else [get_dm_redirect_keyboard()]
            )
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=CORROSION_CLEANING_TEXT,
                attachments=att,
                parse_mode="markdown"
            )
            await event.message.reply("✅ Пост про чистку платы от влаги и окислов опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return  

    # РАЗОВЫЙ АНОНС ПРО РЕКОРДСМЕНА ADM50 (срабатывает на /announce_record от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce_record":
        record_text = (
            "🏆 **Рекордсмен в строю: первое ТО GPS-трекера за 5+ лет работы!** 🐎📡\n\n"
            "Сегодня на обслуживании побывал настоящий ветеран — трекер **ADM50**, который отработал в полях более пяти лет без единого ремонта и замены батареи.\n\n"
            "Честно говоря, результаты вскрытия приятно удивили:\n"
            "• **Идеальное состояние платы:** внутри всё абсолютно чисто, без единого намёка на влагу или окислы — трекер всё это время жил строго во влагозащитном боксе.\n"
            "• **Грамотная эксплуатация АКБ:** родной аккумулятор за 5 лет выработал около 80% ресурса. Владелец заряжал прибор только штатным низкотоковым зарядником и не хранил его зимой разряженным в «ноль» — благодаря этому батарея отработала вдвое дольше обычного. Установили свежий усиленный аккумулятор **Easylander 3200 мА·ч** — хватит ещё на долгие годы.\n"
            "• **Свежая прошивка и стабильный сервер:** обновили ПО с версии 2020 года до самой актуальной (закрыли 6 важных обновлений) и перевели прибор с зарубежного сервера на российский.\n\n"
            "💡 **Вывод для всех владельцев:** герметичный бокс, комплектная зарядка и правильное межсезонное хранение реально продлевают жизнь трекеру на годы. За 5 лет ветерану потребовалось только освежить батарею, ПО и заменить уплотнительную резинку на защитной коробке.\n\n"
            "Трекер протестирован и готов к новому сезону! 🚀\n\n"
            "👇 Записаться на обслуживание, замену АКБ или заказать влагозащитный бокс можно в личных сообщениях с помощником:"
        )
        try:
            att = (
                [InputMedia(path="record_adm50.jpg"), get_dm_redirect_keyboard()]
                if os.path.exists("record_adm50.jpg")
                else [get_dm_redirect_keyboard()]
            )
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=record_text,
                attachments=att,
                parse_mode="markdown"
            )
            await event.message.reply("✅ Пост про трекер-рекордсмен опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return   

    # РАЗОВЫЙ АНОНС ПРО НОВОГОДНЕЕ ЧУДО СО ЩЕНКОМ (срабатывает на /announce_miracle от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce_miracle":
        miracle_text = (
            "🎄 **Настоящее новогоднее чудо со счастливым финалом!** 🐶❤️\n\n"
            "Сегодня всей семьёй переживали за малыша по кличке **Кинг**: этот маленький пёс в самый мороз ушёл от посёлка за **67 километров**! Больше суток о нём не было никаких новостей — в тех местах совсем не было связи, точка на карте замерла, а заряда оставалось совсем немного. Каждая минута ожидания тянулась бесконечно…\n\n"
            "Но благодаря GPS-трекеру на шлейке надежда оставалась: мы подключились, в ручном режиме отработали с прибором, смогли поймать свежую координату и подсказали точное место на карте. Хозяйка сразу отправилась на поиски — и уже через полчаса прислала это фото! **Кинг услышал знакомый звук машины и сам выбежал навстречу — живой, невредимый и счастливый!** 🐾\n\n"
            "Как написала сама хозяйка: *«Если бы не трекер, я не знаю, как бы он выжил!»* Ради таких моментов и таких кадров всё и затевалось. Пусть перед Новым годом и ваши питомцы, и табуны всегда будут под надёжным присмотром и вовремя возвращаются домой! 🐎❄️✨"
        )
        try:
            att = [InputMedia(path="miracle_dog.jpg")] if os.path.exists("miracle_dog.jpg") else None
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=miracle_text,
                attachments=att,
                parse_mode="markdown"
            )
            await event.message.reply("✅ Пост про новогоднее чудо с Кингом опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return

    # РАЗОВЫЙ АНОНС ПРО ТРИ ТРЕКЕРА ADM50 (срабатывает на /announce_three от админа в личке)
    if is_private and sender_id == ADMIN_ID and text_lower == "/announce_three":
        three_text = (
            "🐎 **Когда решил взять табун под контроль без полумер: «Первый», «Второй», «Третий» — уже у хозяина!** 📡\n\n"
            "Сегодня клиент забрал целый комплект надёжных **ADM50** в полном боевом снаряжении: сразу три трекера, с полным комплектом.\n\n"
            "Что особенно радует в этой истории: человек раньше вообще не пользовался GPS-трекерами, но зашёл в тему максимально основательно. Сразу закрыл вопрос по ключевым лошадям — чтобы не искать табун по полям наугад, а спокойно видеть всю картину на экране телефона. Приборы настроены и промаркированы — остаётся только надеть на лошадей.\n\n"
            "💡 **И ещё один удачный момент — клиент успел забрать комплект вовремя, по старым ценам до Нового года!**\n"
            "С нового года прайс на оборудование обновится, поэтому если вы тоже присматривались к трекерам к новому сезону или хотели усилить контроль за табуном — сейчас самое время урвать по текущей стоимости.\n\n"
            "👇 Посмотреть актуальные цены, сравнить модели или написать мне в личку для заказа можно через помощника по кнопке ниже:"
        )
        try:
            att = (
                [InputMedia(path="three_adm50.jpg"), get_dm_redirect_keyboard()]
                if os.path.exists("three_adm50.jpg")
                else [get_dm_redirect_keyboard()]
            )
            await bot.send_message(
                chat_id=GROUP_CHAT_ID,
                text=three_text,
                attachments=att,
                parse_mode="markdown"
            )
            await event.message.reply("✅ Вечерний релиз про три трекера ADM50 опубликован в общем чате!")
        except Exception as e:
            await event.message.reply(f"❌ Ошибка при отправке анонса: {e}")
        return   
    
    # РУЧНАЯ РАССЫЛКА ПО БАЗЕ ПОЛЬЗОВАТЕЛЕЙ ИЗ ЛИЧКИ (/send_all Текст)
    if is_private and sender_id == ADMIN_ID and (text_lower == "/send_all" or text_lower.startswith("/send_all ")):
        broadcast_text = text[len("/send_all"):].strip()
        if not broadcast_text:
            await event.message.reply(
                "ℹ️ Чтобы сделать рассылку, напишите команду и текст через пробел.\n\n"
                "**Пример:**\n`/send_all Пришла свежая партия трекеров ADM50! Для заказа нажмите кнопку ниже.`",
                parse_mode="markdown"
            )
            return

        # Проверяем, есть ли прикреплённое фото в вашем сообщении
        photo_att = None
        if getattr(event.message.body, "attachments", None):
            for att in event.message.body.attachments:
                if str(getattr(att, "type", "")).lower() == "image":
                    payload_obj = getattr(att, "payload", None)
                    token = getattr(payload_obj, "token", None) if payload_obj else None
                    photo_id = getattr(payload_obj, "photo_id", None) if payload_obj else None
                    if token:
                        payload_dict = {"token": token}
                        if photo_id is not None:
                            payload_dict["photo_id"] = photo_id
                        photo_att = AttachmentUpload(type="image", payload=payload_dict)
                    break

        users_count = 0
        if os.path.exists(STATS_FILE):
            try:
                with open(STATS_FILE, "r", encoding="utf-8") as f:
                    users_count = len(json.load(f).get("users", []))
            except Exception:
                pass

        PENDING_BROADCAST[ADMIN_ID] = {
            "text": broadcast_text,
            "photo": photo_att
        }

        confirm_kb = InlineKeyboardBuilder()
        confirm_kb.row(CallbackButton(text=f"✅ Подтвердить и разослать ({users_count} чел.)", payload="broadcast_confirm", intent="positive"))
        confirm_kb.row(CallbackButton(text="❌ Отмена", payload="broadcast_cancel"))

        preview_atts = [photo_att, confirm_kb.as_markup()] if photo_att else [confirm_kb.as_markup()]
        await event.message.reply(
            text=f"👀 **Предпросмотр рассылки ({users_count} получателей):**\n\n{broadcast_text}",
            attachments=preview_atts,
            parse_mode="markdown"
        )
        return   
    
    # В. ГЛАВНОЕ МЕНЮ
    menu_triggers = ["/start", "/help", "меню", "помощь", "команды", "справка"]
    if text_lower in menu_triggers:
        record_stat("menu_open", sender_id)
        if not is_private:
            await event.message.reply(
                text="🧭 Чтобы не засорять общий чат, нажмите кнопку ниже — я открою меню с ценами и инструкциями в личных сообщениях:",
                attachments=[get_dm_redirect_keyboard()]
            )
        else:
            await event.message.reply(
                text="🧭 **Помощник чата «Табун под контролем»**\n\nВыберите нужный раздел ниже:",
                attachments=[get_menu_keyboard()],
                parse_mode="markdown"
            )
        return
    
      # Г. ЦЕНЫ
    price_triggers = ["стоимость", "цена", "прайс", "сколько стоит", "почем", "почём"]
    if len(text_lower) < 45 and any(w in text_lower for w in price_triggers):
        if not is_private:
            sent = await event.message.reply(
                "💰 Актуальные цены и условия заказа доступны в личных сообщениях с помощником:",
                attachments=[get_dm_redirect_keyboard()]
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            await event.message.reply(PRICE_TEXT, attachments=[get_contact_admin_keyboard()])
        return

    # Д. КАК КУПИТЬ / ЗАКАЗАТЬ
    order_triggers = ["как купить", "как заказать", "где приобрести", "где купить",
        "как оформить", "хочу купить", "хочу заказать", "заказать трекер", "купить трекер"]
    if len(text_lower) < 50 and any(w in text_lower for w in order_triggers):
        if not is_private:
            sent = await event.message.reply(
                "🛒 Оформить заказ и узнать условия доставки можно в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()]
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            await event.message.reply(ORDER_TEXT, attachments=[get_contact_admin_keyboard()])
        return
    
    # Д1. УСЛУГИ И КОМПЛЕКТУЮЩИЕ
    services_triggers = [
        "услуги", "ремонт", "диагностик", "замена акб", "замена батареи", "сим отсек",
        "сим-отсек", "микросим", "microsim", "коробка", "бокс", "ремень",
        "карман", "пожарный рукав", "рукав", "интервал сна", "период сна", "комплектующие",
        "чистк", "ультразвук", "уз ванн", "уз-ванн", "окисл", "влаг", "утопил", "намочил", "коррози"
    ]
    if len(text_lower) < 55 and any(w in text_lower for w in services_triggers):
        if not is_private:
            sent = await event.message.reply(
                "🛠 Прайс на услуги, ремонт и комплектующие доступен в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()]
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            await event.message.reply(SERVICES_TEXT, attachments=[get_services_keyboard()], parse_mode="markdown")
        return
    
    # Д2. АВТОПОИЛКИ ISTOK
    drinkers_triggers = ["поилк", "автопоилк", "istok", "исток"]
    if len(text_lower) < 55 and any(w in text_lower for w in drinkers_triggers):
        record_stat("menu_drinkers", sender_id)
        if not is_private:
            sent = await event.message.reply(
                "🚰 Каталог, характеристики и цены на **автопоилки Istok** доступны в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()],
                parse_mode="markdown"
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            await event.message.reply(DRINKERS_MENU_TEXT, attachments=[get_drinkers_menu_keyboard()], parse_mode="markdown")
        return
    
    # Д3. ПАРТНЁР: КОННАЯ АМУНИЦИЯ
    ammo_triggers = [
        "амуници", "аммуници", "уздечк", "седл", "недоузд", "попон", "упряж",
        "чеми", "черми", "копыт", "клещ", "нагайк", "камч", "фурнитур", "стремен", "подпруг"
    ]
    if len(text_lower) < 55 and any(w in text_lower for w in ammo_triggers):
        record_stat("menu_ammunition", sender_id)
        if not is_private:
            sent = await event.message.reply(
                "🐴 Контакты и каталог магазина **«Конная Амуниция — Абакан»** (с отправкой по РФ) доступны в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()],
                parse_mode="markdown"
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            att = [InputMedia(path="ammunition.jpg"), get_ammunition_keyboard()] if os.path.exists("ammunition.jpg") else [get_ammunition_keyboard()]
            await event.message.reply(AMMUNITION_TEXT, attachments=att, parse_mode="markdown")
        return   
    
    # Е. ПОДРОБНО ПРО ADM50
    adm_triggers = ["адм50", "адм 50", "adm50", "adm 50", "про адм"]
    if len(text_lower) < 50 and any(w in text_lower for w in adm_triggers):
        if not is_private:
            sent = await event.message.reply(
                "🔋 Подробное описание и фото трекера **ADM50** смотрите в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()],
                parse_mode="markdown"
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            att = [InputMedia(path="adm50.jpg"), get_adm50_keyboard()] if os.path.exists("adm50.jpg") else [get_adm50_keyboard()]
            await event.message.reply(ADM50_TEXT, attachments=att, parse_mode="markdown")
        return
      
    # Ж. ПОДРОБНО ПРО BOSTON
    boston_triggers = ["бостон", "boston", "про бостон"]
    if len(text_lower) < 50 and any(w in text_lower for w in boston_triggers):
        if not is_private:
            sent = await event.message.reply(
                "📍 Подробное описание и фото трекера **Boston** смотрите в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()],
                parse_mode="markdown"
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            att = [InputMedia(path="boston.jpg"), get_boston_keyboard()] if os.path.exists("boston.jpg") else [get_boston_keyboard()]
            await event.message.reply(BOSTON_TEXT, attachments=att, parse_mode="markdown")
        return

    # З. ОБЩИЙ ОБЗОР ТРЕКЕРОВ
    trackers_triggers = ["трекеры", "о трекерах", "модели", "характеристики", "сравнение"]
    if len(text_lower) < 50 and any(w in text_lower for w in trackers_triggers):
        if not is_private:
            sent = await event.message.reply(
                "📡 Сравнение моделей **ADM50 и Boston** доступно в личке с помощником:",
                attachments=[get_dm_redirect_keyboard()],
                parse_mode="markdown"
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            await event.message.reply(TRACKERS_TEXT, attachments=[get_back_menu_keyboard()], parse_mode="markdown")
        return

    # И. ВИДЕОИНСТРУКЦИИ И НАСТРОЙКА
    video_triggers = [
        "видео", "инструкция", "инструкции", "обучение", "как включить",
        "зарядк", "заряжать", "симкарт", "сим-карт", "сим карт", "геозон",
        "идти к трекеру", "найти трекер", "закрепить", "на лошад", "крепить", "настроить"
    ]
    if len(text_lower) < 60 and any(w in text_lower for w in video_triggers):
        if not is_private:
            sent = await event.message.reply(
                "🎬 Обучающие видеоинструкции доступны в личных сообщениях с помощником:",
                attachments=[get_dm_redirect_keyboard()]
            )
            asyncio.create_task(delete_later(sent, 120))
        else:
            await event.message.reply(
                text="🎬 **Обучающие видеоинструкции**\n\nВыберите раздел или модель трекера:",
                attachments=[get_videos_models_keyboard()],
                parse_mode="markdown"
            )
        return
    
    # К0. ПЕРЕХВАТ ЧАСТЫХ ВОПРОСОВ (FAQ) В ЛИЧКЕ
    if is_private and text.strip():
        if any(w in text_lower for w in ["первый запуск", "как запустить", "начать работу", "активировать трекер", "новый трекер"]):
            record_stat("faq_first_start", sender_id)
            await event.message.reply(FAQ_FIRST_START_TEXT, attachments=[get_faq_first_start_keyboard()], parse_mode="markdown")
            return     
        if any(w in text_lower for w in ["не работает", "нет связи", "пропал", "не ловит", "не передает", "не передаёт", "офлайн", "не выходит"]):
            record_stat("faq_no_signal", sender_id)
            await event.message.reply(FAQ_NO_SIGNAL_TEXT, attachments=[get_faq_help_or_admin_keyboard()], parse_mode="markdown")
            return
        if any(w in text_lower for w in ["тариф", "оператор", "какую сим", "какая сим", "баланс", "110", "смс", "sms"]):
            record_stat("faq_sim_choice", sender_id)
            await event.message.reply(FAQ_SIM_CHOICE_TEXT, attachments=[get_faq_back_keyboard()], parse_mode="markdown")
            return
        if any(w in text_lower for w in ["хранение", "на зиму", "сколько заряжать", "аккумулятор", "акб", "батаре", "зарядник"]):
            record_stat("faq_battery", sender_id)
            await event.message.reply(FAQ_BATTERY_TEXT, attachments=[get_faq_back_keyboard()], parse_mode="markdown")
            return
        if any(w in text_lower for w in ["ошейник", "ремень", "грив", "шею", "куда крепить", "рукав"]):
            record_stat("faq_mount", sender_id)
            await event.message.reply(FAQ_MOUNT_TEXT, attachments=[get_faq_back_keyboard()], parse_mode="markdown")
            return
        if any(w in text_lower for w in ["вопрос", "частые", "faq", "проблема", "сломал"]):
            record_stat("menu_faq", sender_id)
            await event.message.reply(
                text="❓ **Частые вопросы и решение проблем**\n\nВыберите вашу ситуацию ниже — в 95% случаев решение уже есть здесь:",
                attachments=[get_faq_keyboard()],
                parse_mode="markdown"
            )
            return
        
    # К-СОН. ПРИЁМ ЗАПОЛНЕННОГО ШАБЛОНА НА ИНТЕРВАЛ СНА
    if is_private and sender_id in WAITING_SLEEP_FORM and text.strip():
        WAITING_SLEEP_FORM.discard(sender_id)
        record_stat("sleep_form_submitted", sender_id)
        await event.message.reply(
            text=(
                "✅ **Заявка на изменение интервала сна принята и передана администратору!**\n\n"
                "Скоро свяжемся с вами для подтверждения и настройки."
            ),
            attachments=[get_back_menu_keyboard()],
            parse_mode="markdown"
        )
        if sender_id != ADMIN_ID:
            try:
                user_link = f"[{sender_name}](max://user/{sender_id})"
                await bot.send_message(
                    user_id=ADMIN_ID,
                    text=(
                        f"⏱ **Заявка на изменение интервала сна от {user_link}:**\n\n"
                        f"{text.strip()}"
                    ),
                    parse_mode="markdown"
                )
            except Exception as e:
                print(f"Не удалось переслать заявку на интервал сна админу: {e}", flush=True)
        return

    # К-ДИАГНОСТИКА. ПРИЁМ ЗАПОЛНЕННОГО ШАБЛОНА НА ДИАГНОСТИКУ
    if is_private and sender_id in WAITING_DIAGNOSTICS_FORM and text.strip():
        WAITING_DIAGNOSTICS_FORM.discard(sender_id)
        record_stat("diagnostics_form_submitted", sender_id)
        await event.message.reply(
            text=(
                "✅ **Заявка на диагностику трекера принята и передана администратору!**\n\n"
                "Скоро проверим данные и свяжемся с вами."
            ),
            attachments=[get_back_menu_keyboard()],
            parse_mode="markdown"
        )
        if sender_id != ADMIN_ID:
            try:
                user_link = f"[{sender_name}](max://user/{sender_id})"
                await bot.send_message(
                    user_id=ADMIN_ID,
                    text=(
                        f"🔍 **Заявка на диагностику трекера (300 руб.) от {user_link}:**\n\n"
                        f"{text.strip()}"
                    ),
                    parse_mode="markdown"
                )
            except Exception as e:
                print(f"Не удалось переслать заявку на диагностику админу: {e}", flush=True)
        return 
    
    # К. УМНЫЙ АВТООТВЕТЧИК В ЛИЧКЕ (GIGACHAT) + УВЕДОМЛЕНИЕ АДМИНУ
    if is_private and text.strip():
        record_unknown_question(text)
        record_stat("ai_question", sender_id)
        ai_reply = await ask_gigachat(sender_id, text)

        if ai_reply:
            await event.message.reply(
                text=ai_reply,
                attachments=[get_contact_admin_keyboard()],
                parse_mode="markdown"
            )
        else:
            await event.message.reply(
                text=(
                    "🤖 Я передал ваш вопрос администратору — ответим максимально быстро!\n\n"
                    "Также вы можете написать напрямую по кнопке ниже или вернуться в меню:"
                ),
                attachments=[get_contact_admin_keyboard()]
            )

        # Отправляем уведомление админу (вместе с тем, что ответил ИИ)
        if sender_id != ADMIN_ID:
            try:
                user_link = f"[{sender_name}](max://user/{sender_id})"
                admin_note = f"📩 **Новый вопрос в боте от {user_link}:**\n\n«{text.strip()}»"
                if ai_reply:
                    admin_note += f"\n\n🤖 **Ответ ИИ:**\n{ai_reply}"
                await bot.send_message(
                    user_id=ADMIN_ID,
                    text=admin_note,
                    parse_mode="markdown"
                )
            except Exception as e:
                print(f"Не удалось переслать вопрос админу: {e}", flush=True)
        return

# ПРИВЕТСТВИЕ И МЕНЮ ПРИ ПЕРВОМ ЗАПУСКЕ БОТА В ЛИЧКЕ (КНОПКА "НАЧАТЬ")
@dp.bot_started()
async def handle_bot_started(event: BotStarted):
    record_stat("menu_open", event.user.user_id)
    await bot.send_message(
        user_id=event.user.user_id,
        text="🧭 **Помощник чата «Табун под контролем»**\n\nВыберите нужный раздел ниже:",
        attachments=[get_menu_keyboard()],
        parse_mode="markdown"
    )

# ОБРАБОТКА НАЖАТИЙ НА КНОПКИ МЕНЮ
@dp.message_callback()
async def handle_menu_callbacks(event: MessageCallback):
    payload = event.callback.payload
    chat_id = event.message.recipient.chat_id
    user_id = event.callback.user.user_id
    record_stat(payload, user_id)
    WAITING_SLEEP_FORM.discard(user_id)
    WAITING_DIAGNOSTICS_FORM.discard(user_id)
    target = {"user_id": user_id} if not chat_id else {"chat_id": chat_id}
    if payload == "back_to_menu":
        await bot.send_message(
            **target,
            text="🧭 **Помощник чата «Табун под контролем»**\n\nВыберите нужный раздел ниже:",
            attachments=[get_menu_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "menu_price":
        await bot.send_message(**target, text=PRICE_TEXT, attachments=[get_contact_admin_keyboard()])
    elif payload == "menu_order":
        await bot.send_message(**target, text=ORDER_TEXT, attachments=[get_contact_admin_keyboard()])
    elif payload == "menu_services":
        await bot.send_message(**target, text=SERVICES_TEXT, attachments=[get_services_keyboard()], parse_mode="markdown")
    elif payload == "menu_drinkers":
        await bot.send_message(**target, text=DRINKERS_MENU_TEXT, attachments=[get_drinkers_menu_keyboard()], parse_mode="markdown")
    elif payload == "menu_ammunition":
        att = [InputMedia(path="ammunition.jpg"), get_ammunition_keyboard()] if os.path.exists("ammunition.jpg") else [get_ammunition_keyboard()]
        await bot.send_message(
            **target,
            text=AMMUNITION_TEXT,
            attachments=att,
            parse_mode="markdown"
        )
    elif payload == "drinkers_poplavok":
        att = [InputMedia(path="istok_poplavok.jpg"), get_drinkers_item_keyboard()] if os.path.exists("istok_poplavok.jpg") else [get_drinkers_item_keyboard()]
        await bot.send_message(**target, text=DRINKERS_POPLAVOK_TEXT, attachments=att, parse_mode="markdown")
    elif payload == "drinkers_open":
        att = [InputMedia(path="istok_open.jpg"), get_drinkers_item_keyboard()] if os.path.exists("istok_open.jpg") else [get_drinkers_item_keyboard()]
        await bot.send_message(**target, text=DRINKERS_OPEN_TEXT, attachments=att, parse_mode="markdown")
    elif payload == "drinkers_individual":
        att = [InputMedia(path="istok_individual.jpg"), get_drinkers_item_keyboard()] if os.path.exists("istok_individual.jpg") else [get_drinkers_item_keyboard()]
        await bot.send_message(**target, text=DRINKERS_INDIVIDUAL_TEXT, attachments=att, parse_mode="markdown")
    elif payload == "drinkers_features":
        await bot.send_message(**target, text=DRINKERS_FEATURES_TEXT, attachments=[get_drinkers_item_keyboard()], parse_mode="markdown")
    elif payload == "service_sleep_interval":
        WAITING_SLEEP_FORM.add(user_id)
        await bot.send_message(
            **target,
            text=SLEEP_INTERVAL_TEMPLATE_TEXT,
            attachments=[get_back_menu_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "service_diagnostics":
        WAITING_DIAGNOSTICS_FORM.add(user_id)
        await bot.send_message(
            **target,
            text=DIAGNOSTICS_TEMPLATE_TEXT,
            attachments=[get_back_menu_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "menu_trackers":
        await bot.send_message(**target, text=TRACKERS_TEXT, attachments=[get_back_menu_keyboard()], parse_mode="markdown")
    elif payload == "menu_adm50":
        att = [InputMedia(path="adm50.jpg"), get_adm50_keyboard()] if os.path.exists("adm50.jpg") else [get_adm50_keyboard()]
        await bot.send_message(**target, text=ADM50_TEXT, attachments=att, parse_mode="markdown")
    elif payload == "menu_boston":
        att = [InputMedia(path="boston.jpg"), get_boston_keyboard()] if os.path.exists("boston.jpg") else [get_boston_keyboard()]
        await bot.send_message(**target, text=BOSTON_TEXT, attachments=att, parse_mode="markdown")
    elif payload == "menu_videos":
        await bot.send_message(
            **target,
            text="🎬 **Обучающие видеоинструкции**\n\nВыберите модель трекера:",
            attachments=[get_videos_models_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "vid_model_app":
        await bot.send_message(
            **target,
            text="📱 **Работа с приложением**\n\nВыберите нужный видеоурок ниже:",
            attachments=[get_app_videos_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "vid_model_adm50":
        await bot.send_message(
            **target,
            text="🔋 **Видеоинструкции для АДМ50**\n\nВыберите нужный урок ниже:",
            attachments=[get_adm50_videos_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "vid_model_boston":
        await bot.send_message(
            **target,
            text="📍 **Видеоинструкции для Boston**\n\nВыберите нужный урок ниже:",
            attachments=[get_boston_videos_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "vid_model_shaiba":
        await bot.send_message(
            **target,
            text="⚪ **Видеоинструкции для трекера «Шайба»**\n\nВыберите нужный урок ниже:",
            attachments=[get_shaiba_videos_keyboard()],
            parse_mode="markdown"
        )

    elif payload == "menu_faq":
        await bot.send_message(
            **target,
            text="❓ **Частые вопросы и решение проблем**\n\nВыберите вашу ситуацию ниже — в 95% случаев решение уже есть здесь:",
            attachments=[get_faq_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "faq_first_start":
        await bot.send_message(
            **target,
            text=FAQ_FIRST_START_TEXT,
            attachments=[get_faq_first_start_keyboard()],
            parse_mode="markdown"
        )     
    elif payload == "faq_no_signal":
        await bot.send_message(
            **target,
            text=FAQ_NO_SIGNAL_TEXT,
            attachments=[get_faq_help_or_admin_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "faq_sim_choice":
        await bot.send_message(
            **target,
            text=FAQ_SIM_CHOICE_TEXT,
            attachments=[get_faq_back_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "faq_battery":
        await bot.send_message(
            **target,
            text=FAQ_BATTERY_TEXT,
            attachments=[get_faq_back_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "faq_mount":
        await bot.send_message(
            **target,
            text=FAQ_MOUNT_TEXT,
            attachments=[get_faq_back_keyboard()],
            parse_mode="markdown"
        )
    elif payload == "broadcast_cancel":
        if user_id == ADMIN_ID:
            PENDING_BROADCAST.pop(ADMIN_ID, None)
            await bot.send_message(**target, text="❌ Рассылка отменена.")
    elif payload == "broadcast_confirm":
        if user_id != ADMIN_ID:
            return
        draft = PENDING_BROADCAST.pop(ADMIN_ID, None)
        if not draft:
            await bot.send_message(**target, text="⚠️ Черновик рассылки не найден или уже отправлен.")
            return

        if not os.path.exists(STATS_FILE):
            await bot.send_message(**target, text="⚠️ Файл базы пользователей stats.json не найден.")
            return

        try:
            with open(STATS_FILE, "r", encoding="utf-8") as f:
                users = json.load(f).get("users", [])
        except Exception as e:
            await bot.send_message(**target, text=f"❌ Ошибка чтения базы: {e}")
            return

        await bot.send_message(**target, text=f"⏳ Запускаю рассылку для {len(users)} пользователей...")

        sent_ok = 0
        sent_fail = 0
        send_atts = [draft["photo"], get_menu_keyboard()] if draft.get("photo") else [get_menu_keyboard()]

        for uid in users:
            try:
                await bot.send_message(
                    user_id=uid,
                    text=draft["text"],
                    attachments=send_atts,
                    parse_mode="markdown"
                )
                sent_ok += 1
                await asyncio.sleep(0.1)
            except Exception:
                sent_fail += 1

        await bot.send_message(
            **target,
            text=(
                f"✅ **Рассылка завершена!**\n\n"
                f"📩 Успешно доставлено: **{sent_ok}**\n"
                f"🚫 Не доставлено (бот остановлен/заблокирован): **{sent_fail}**"
            ),
            parse_mode="markdown"
        )       
        
WINTER_STORAGE_TEXT = """❄️ **Важная памятка: как правильно убрать трекер на зимнее хранение**

Если вы снимаете трекер с лошади и убираете его до весны, соблюдайте 3 простых шага, чтобы аккумулятор не вышел из строя за зиму:

1️⃣ **Подзарядите трекер примерно 2 часа.** Полный заряд занимает около 3–3,5 часов, а для зимнего хранения оптимально зарядить батарею на 70–80% — **2 часов на зарядке вполне достаточно**.
2️⃣ **Отключите кабель зарядки.**
3️⃣ ⚠️ **ОБЯЗАТЕЛЬНО ВЫКЛЮЧИТЕ ТРЕКЕР ВРУЧНУЮ!**

❗️ **Обратите внимание:** при подключении зарядного устройства **трекер включается автоматически**. Если просто выдернуть провод и убрать прибор в шкаф, он останется включённым, продолжит искать сеть и за зиму полностью разрядит батарею в «глубокий ноль».

🎬 Как правильно включать и выключать прибор, можно посмотреть в разделе **«Видеоинструкции»** в помощнике 👇"""

SIM_REMINDER_TEXT = """📅 **Ежемесячное напоминание: проверьте оплату трекеров!**

Наступило 1-е число месяца — самое время проверить баланс, чтобы табун всегда оставался на связи:

1️⃣ **Оплатите SIM-карты в трекерах** — проверьте баланс номера, чтобы связь не прервалась в нужный момент.
2️⃣ **Пополните баланс личного кабинета (для тех, кто на платном тарифе)** — стоимость составляет **110 рублей за один трекер**.

Если возникнут вопросы по работе трекера или настройке — загляните в меню помощника 👇"""

BATTERY_DEGRADATION_TEXT = """🔋 **Почему трекер со временем держит заряд меньше: простая физика работы аккумулятора**

Многие спрашивают, почему через пару сезонов активной работы трекер начинает разряжаться быстрее, чем новый. С самим прибором всё в порядке — дело в естественных законах физики.

В наших трекерах установлены современные литий-полимерные (Li-Po) аккумуляторы. Они лёгкие и ёмкие, но, как и батарея в любом смартфоне, со временем **естественно деградируют (стареют)**.

**Как это происходит на простом языке:**
1. **Внутреннее сопротивление:** при каждом цикле заряда-разряда внутри батареи образуется микроскопический налёт на электродах. Ионам лития становится сложнее двигаться между пластинами — батарея быстрее «устаёт» и отдаёт меньше энергии, чем с завода.
2. **Ударные нагрузки в момент связи:** GPS-трекер 99% времени «спит», но в момент выхода на связь ему нужен резкий импульс тока для передачи данных по сотовой сети (особенно в глухих местах со слабым сигналом). У старого аккумулятора при таком рывке резко проседает напряжение, и прибор отключается раньше времени.
3. **Влияние морозов и хранения:** работа в сильные морозы ускоряет химические процессы старения, а длительное хранение в полностью разряженном состоянии («в ноль») может необратимо снизить ёмкость ячейки.

💡 **Что делать, если заметили, что автономность снизилась?**
Покупать новый трекер не нужно! Сам электронный блок служит годами — достаточно просто освежить источник питания.

Вы всегда можете **привезти трекер лично (в Абакане) или отправить его нам удобной доставкой** (СДЭК, Почта России, Ozon, WB) для профессиональной замены аккумулятора (**1 500 руб.**). Ставим свежий, проверенный АКБ нужной ёмкости — и прибор снова работает как новый!

👇 По всем вопросам и для отправки на замену АКБ нажмите кнопку ниже или напишите мне в личные сообщения:"""

async def send_monthly_sim_reminder():
    # 1. Отправляем в общий чат
    try:
        await bot.send_message(
            chat_id=GROUP_CHAT_ID,
            text=SIM_REMINDER_TEXT,
            attachments=[get_dm_redirect_keyboard()],
            parse_mode="markdown"
        )
        print("Напоминание про оплату отправлено в общий чат.", flush=True)
    except Exception as e:
        print(f"Ошибка отправки напоминания в общий чат: {e}", flush=True)

    # 2. Отправляем в личку всем, кто запускал бота (из stats.json)
    if not os.path.exists(STATS_FILE):
        return

    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        users = data.get("users", [])
    except Exception as e:
        print(f"Ошибка чтения базы пользователей для рассылки: {e}", flush=True)
        return

    sent_count = 0
    for uid in users:
        try:
            await bot.send_message(
                user_id=uid,
                text=SIM_REMINDER_TEXT,
                attachments=[get_menu_keyboard()],
                parse_mode="markdown"
            )
            sent_count += 1
            await asyncio.sleep(0.1)
        except Exception:
            pass

    print(f"Напоминание про оплату разослано в личку: {sent_count} пользователям.", flush=True)

async def scheduler_task():
    stop_winter_date = datetime(2027, 2, 15, 23, 59)
    last_winter_day = None
    last_sim_month = None
    last_battery_month = None
    last_hosting_day = None
    last_corrosion_day = None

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

        # Г. ПАМЯТКА ПРО ОКИСЛЫ И ЧИСТКУ В УЗ-ВАННЕ (раз в 2 недели: по чётным неделям в среду в 12:00)
        week_num = now.isocalendar()[1]
        if now.weekday() == 2 and (week_num % 2 == 0) and now.hour == 12 and last_corrosion_day != now.date():
            try:
                att = (
                    [InputMedia(path="corrosion.jpg"), get_dm_redirect_keyboard()]
                    if os.path.exists("corrosion.jpg")
                    else [get_dm_redirect_keyboard()]
                )
                await bot.send_message(
                    chat_id=GROUP_CHAT_ID,
                    text=CORROSION_CLEANING_TEXT,
                    attachments=att,
                    parse_mode="markdown"
                )
                last_corrosion_day = now.date()
                print(f"Памятка про чистку платы отправлена в чат ({now.date()}).", flush=True)
            except Exception as e:
                print(f"Ошибка отправки памятки про чистку платы: {e}", flush=True)

        # Д. ЛИЧНОЕ НАПОМИНАНИЕ АДМИНУ ОБ ОПЛАТЕ ХОСТИНГА (1-го и 3-го числа в 13:00)
        if now.day in (1, 3) and now.hour == 13 and last_hosting_day != now.date():
            try:
                hosting_kb = InlineKeyboardBuilder()
                hosting_kb.row(LinkButton(text="💳 Перейти в личный кабинет Bothost", url="https://bothost.ru"))
                if now.day == 1:
                    remind_text = (
                        "🔔 **Напоминание администратору: скоро продление хостинга!**\n\n"
                        "До окончания оплаченного периода на **Bothost** осталось ~3–4 дня.\n"
                        "💡 *Совет:* перед оплатой отправьте сюда команду `/backup`, чтобы сохранить актуальную базу пользователей."
                    )
                else:
                    remind_text = (
                        "🚨 **Контрольное напоминание: завтра заканчивается тариф Bothost!**\n\n"
                        "Не забудьте продлить оплату, чтобы бот продолжал работать без остановки."
                    )
                await bot.send_message(
                    user_id=ADMIN_ID,
                    text=remind_text,
                    attachments=[hosting_kb.as_markup()],
                    parse_mode="markdown"
                )
                last_hosting_day = now.date()
                print(f"Напоминание про оплату хостинга отправлено админу ({now.date()}).", flush=True)
            except Exception as e:
                print(f"Ошибка отправки напоминания про хостинг: {e}", flush=True)

        await asyncio.sleep(300)

async def main():
    print(f"Токен загружен: {bool(TOKEN)}, длина: {len(TOKEN) if TOKEN else 0}", flush=True)
    try:
        print("Запускаю polling и планировщик...", flush=True)
        asyncio.create_task(scheduler_task())
        await dp.start_polling(bot)
        print("Polling завершился сам без ошибки!", flush=True)
    except Exception as e:
        print(f"Ошибка при работе бота: {type(e).__name__}: {e}", flush=True)

if __name__ == "__main__":
    asyncio.run(main())
