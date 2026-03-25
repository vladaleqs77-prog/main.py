import telebot
from telebot import types
import random
import time

TOKEN="8423695999:AAGtm7ZQY6ld6VOd_yzBeL-ujw8zOS8o1hg"

bot = telebot.TeleBot(TOKEN, parse_mode="HTML")

# Хранилище игр по chat_id
games = {}


def create_game(chat_id, creator_id):
    games[chat_id] = {
        "creator_id": creator_id,
        "registration_open": True,
        "players": {},  # user_id: {"name": str, "username": str}
        "panel_message_id": None,
        "phase": "registration",
        "roles": {},
        "started": False
    }


def get_main_keyboard(chat_id):
    game = games[chat_id]
    markup = types.InlineKeyboardMarkup(row_width=2)

    join_btn = types.InlineKeyboardButton("✅ Присоединиться", callback_data=f"join_{chat_id}")
    extend_btn = types.InlineKeyboardButton("⏳ Продлить регистрацию", callback_data=f"extend_{chat_id}")
    close_btn = types.InlineKeyboardButton("🔒 Завершить регистрацию", callback_data=f"close_{chat_id}")
    start_btn = types.InlineKeyboardButton("🎬 Начать игру", callback_data=f"startgame_{chat_id}")

    night_btn = types.InlineKeyboardButton("🌙 Начать ночь", callback_data=f"night_{chat_id}")
    day_btn = types.InlineKeyboardButton("☀️ Начать день", callback_data=f"day_{chat_id}")
    vote_btn = types.InlineKeyboardButton("🗳 Голосование", callback_data=f"vote_{chat_id}")
    end_btn = types.InlineKeyboardButton("🏁 Завершить игру", callback_data=f"endgame_{chat_id}")

    if not game["started"]:
        markup.add(join_btn)
        markup.add(extend_btn, close_btn)
        markup.add(start_btn)
    else:
        markup.add(night_btn, day_btn)
        markup.add(vote_btn, end_btn)

    return markup


def get_players_text(chat_id):
    game = games[chat_id]
    players = list(game["players"].values())

    if not players:
        return "1. —\n2. —\n3. —\n4. —\n5. —"

    lines = []
    for i, player in enumerate(players, start=1):
        name = player["name"]
        username = player["username"]
        if username:
            lines.append(f"{i}. {name} (@{username})")
        else:
            lines.append(f"{i}. {name}")

    return "\n".join(lines)


def get_registration_text(chat_id):
    game = games[chat_id]
    status = "🟢 Открыта" if game["registration_open"] else "🔴 Закрыта"

    text = (
        f"🏚 <b>Игра «Извне»</b>\n\n"
        f"Город снова собирает жителей, но никто не знает, кто скрывает правду, "
        f"а кто уже давно служит тьме.\n\n"
        f"<b>Регистрация:</b> {status}\n\n"
        f"<b>Список участников:</b>\n"
        f"{get_players_text(chat_id)}\n\n"
        f"Нажми <b>«Присоединиться»</b>, чтобы войти в игру.\n\n"
        f"<b>Управление для ведущего:</b>\n"
        f"— продлить регистрацию\n"
        f"— завершить регистрацию\n"
        f"— начать игру"
    )
    return text


def get_game_panel_text(chat_id):
    game = games[chat_id]
    phase_names = {
        "started": "Игра началась",
        "night": "Ночь",
        "day": "День",
        "vote": "Голосование",
    }
    phase_text = phase_names.get(game["phase"], "Игра идёт")

    text = (
        f"🏚 <b>Игра «Извне»</b>\n\n"
        f"<b>Статус:</b> {phase_text}\n\n"
        f"<b>Участники:</b>\n{get_players_text(chat_id)}\n\n"
        f"Следите за сообщениями ведущего и действиями в чате."
    )
    return text


def update_panel(chat_id):
    if chat_id not in games:
        return

    game = games[chat_id]
    msg_id = game["panel_message_id"]
    if not msg_id:
        return

    try:
        if not game["started"]:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=get_registration_text(chat_id),
                reply_markup=get_main_keyboard(chat_id)
            )
        else:
            bot.edit_message_text(
                chat_id=chat_id,
                message_id=msg_id,
                text=get_game_panel_text(chat_id),
                reply_markup=get_main_keyboard(chat_id)
            )
    except Exception:
        pass


def is_admin(chat_id, user_id):
    try:
        member = bot.get_chat_member(chat_id, user_id)
        return member.status in ["creator", "administrator"]
    except Exception:
        return False


def build_roles(player_ids):
    count = len(player_ids)
    roles = []

    # Минимальная логика ролей
    # 4-5 игроков
    # 6-8 игроков
    # 9+ игроков
    if count < 4:
        return None

    if count == 4:
        roles = [
            "Ночная сущность",
            "Бойд",
            "Житель городка",
            "Житель городка"
        ]
    elif count == 5:
        roles = [
            "Ночная сущность",
            "Бойд",
            "Табита",
            "Житель городка",
            "Житель городка"
        ]
    elif count == 6:
        roles = [
            "Ночная сущность",
            "Ночная сущность",
            "Бойд",
            "Табита",
            "Житель городка",
            "Житель городка"
        ]
    elif count == 7:
        roles = [
            "Ночная сущность",
            "Ночная сущность",
            "Бойд",
            "Табита",
            "Виктор",
            "Житель городка",
            "Житель городка"
        ]
    elif count == 8:
        roles = [
            "Ночная сущность",
            "Ночная сущность",
            "Бойд",
            "Табита",
            "Виктор",
            "Сара",
            "Житель городка",
            "Житель городка"
        ]
    else:
        # 9 и больше
        mafia_count = max(2, count // 3)
        roles = ["Ночная сущность"] * mafia_count
        special_roles = ["Бойд", "Табита", "Виктор", "Сара"]
        roles.extend(special_roles)

        while len(roles) < count:
            roles.append("Житель городка")

    random.shuffle(roles)
    return dict(zip(player_ids, roles))


def role_description(role):
    descriptions = {
        "Житель городка": (
            "🏠 <b>Твоя роль: Житель городка</b>\n\n"
            "Твоя задача — пережить события ночи, вычислить Ночные сущности "
            "и помочь остальным выжить."
        ),
        "Ночная сущность": (
            "🌑 <b>Твоя роль: Ночная сущность</b>\n\n"
            "Ты скрываешься среди жителей.\n"
            "Твоя задача — убирать игроков ночью и не выдать себя днём."
        ),
        "Бойд": (
            "🛡 <b>Твоя роль: Бойд</b>\n\n"
            "Ты пытаешься защитить город и выяснить, кто скрывается среди жителей."
        ),
        "Табита": (
            "💡 <b>Твоя роль: Табита</b>\n\n"
            "Ты можешь помогать игрокам пережить тёмные времена и поддерживать выживших."
        ),
        "Виктор": (
            "🖼 <b>Твоя роль: Виктор</b>\n\n"
            "Ты чувствуешь, что в этом месте всё не так просто. Иногда ты видишь больше других."
        ),
        "Сара": (
            "🔮 <b>Твоя роль: Сара</b>\n\n"
            "Ты связана с тайнами этого места. Твои действия могут изменить ход игры."
        )
    }
    return descriptions.get(role, f"Твоя роль: {role}")


@bot.message_handler(commands=["start"])
def start_command(message):
    chat_id = message.chat.id
    user_id = message.from_user.id

    # Если это личка
    if message.chat.type == "private":
        bot.send_message(
            chat_id,
            "Привет. Я бот для игры <b>«Извне»</b>.\n\n"
            "Чтобы участвовать в игре, открой меня в личке, а потом возвращайся в группу.\n"
            "Когда ведущий начнёт игру, я пришлю тебе роль сюда."
        )
        return

    # Если группа/супергруппа
    create_game(chat_id, user_id)

    sent = bot.send_message(
        chat_id,
        get_registration_text(chat_id),
        reply_markup=get_main_keyboard(chat_id)
    )

    games[chat_id]["panel_message_id"] = sent.message_id

    try:
        bot.pin_chat_message(chat_id, sent.message_id, disable_notification=True)
    except Exception:
        bot.send_message(
            chat_id,
            "⚠️ Не удалось закрепить сообщение.\n"
            "Сделай бота админом и дай право закреплять сообщения."
        )


@bot.callback_query_handler(func=lambda call: True)
def callback_handler(call):
    try:
        data = call.data
        parts = data.split("_", 1)
        action = parts[0]
        chat_id = int(parts[1])

        if chat_id not in games:
            bot.answer_callback_query(call.id, "Игра не найдена.")
            return

        game = games[chat_id]
        user_id = call.from_user.id
        user_name = call.from_user.first_name or "Игрок"
        username = call.from_user.username

        # JOIN
        if action == "join":
            if game["started"]:
                bot.answer_callback_query(call.id, "Игра уже началась.")
                return

            if not game["registration_open"]:
                bot.answer_callback_query(call.id, "Регистрация уже закрыта.")
                return

            if user_id in game["players"]:
                bot.answer_callback_query(call.id, "Ты уже в списке.")
                return

            game["players"][user_id] = {
                "name": user_name,
                "username": username
            }

            update_panel(chat_id)

            bot.answer_callback_query(call.id, "Ты зарегистрирован.")
            try:
                bot.send_message(
                    user_id,
                    "✅ Ты успешно зарегистрирован в игре <b>«Извне»</b>.\n"
                    "Жди начала. Когда ведущий запустит игру, я пришлю тебе роль."
                )
            except Exception:
                bot.send_message(
                    chat_id,
                    f"⚠️ {user_name}, открой бота в личке и нажми /start, "
                    f"иначе я не смогу отправить тебе роль."
                )
            return

        # Только админ
        if not is_admin(chat_id, user_id):
            bot.answer_callback_query(call.id, "Только админ/ведущий может это делать.")
            return

        # EXTEND
        if action == "extend":
            game["registration_open"] = True
            game["phase"] = "registration"
            update_panel(chat_id)
            bot.answer_callback_query(call.id, "Регистрация продлена.")
            bot.send_message(
                chat_id,
                "⏳ <b>Регистрация продлена.</b>\n\n"
                "Кто ещё не успел войти — сейчас можно присоединиться."
            )
            return

        # CLOSE
        if action == "close":
            game["registration_open"] = False
            update_panel(chat_id)
            bot.answer_callback_query(call.id, "Регистрация закрыта.")
            bot.send_message(
                chat_id,
                "🔒 <b>Регистрация завершена.</b>\n"
                "Новые игроки больше не принимаются."
            )
            return

        # START GAME
        if action == "startgame":
            player_ids = list(game["players"].keys())

            if len(player_ids) < 4:
                bot.answer_callback_query(call.id, "Нужно минимум 4 игрока.")
                return

            game["registration_open"] = False
            game["started"] = True
            game["phase"] = "started"

            roles = build_roles(player_ids)
            if roles is None:
                bot.answer_callback_query(call.id, "Не удалось распределить роли.")
                return

            game["roles"] = roles
            update_panel(chat_id)

            bot.answer_callback_query(call.id, "Игра началась.")

            bot.send_message(
                chat_id,
                "🎬 <b>Игра начинается.</b>\n\n"
                "Роли распределяются.\n"
                "Каждому игроку сейчас придёт его тайная роль в личные сообщения.\n\n"
                "Не раскрывайте свою роль другим."
            )

            failed = []
            for pid, role in roles.items():
                try:
                    bot.send_message(pid, role_description(role))
                except Exception:
                    failed.append(game["players"][pid]["name"])

            if failed:
                bot.send_message(
                    chat_id,
                    "⚠️ Не всем удалось отправить роли в личку.\n"
                    "Эти игроки должны открыть бота и нажать /start:\n"
                    + "\n".join([f"— {name}" for name in failed])
                )

            time.sleep(1)
            bot.send_message(
                chat_id,
                "🌙 <b>Наступает ночь.</b>\n\n"
                "Город затихает.\n"
                "Двери закрыты, талисманы на местах, но опасность всё равно рядом."
            )
            return

        # NIGHT
        if action == "night":
            if not game["started"]:
                bot.answer_callback_query(call.id, "Игра ещё не началась.")
                return

            game["phase"] = "night"
            update_panel(chat_id)
            bot.answer_callback_query(call.id, "Фаза: ночь.")
            bot.send_message(
                chat_id,
                "🌙 <b>Наступает ночь.</b>\n\n"
                "Город затихает.\n"
                "Игроки с ночными ролями, проверьте личные сообщения и сделайте свой выбор."
            )
            return

        # DAY
        if action == "day":
            if not game["started"]:
                bot.answer_callback_query(call.id, "Игра ещё не началась.")
                return

            game["phase"] = "day"
            update_panel(chat_id)
            bot.answer_callback_query(call.id, "Фаза: день.")
            bot.send_message(
                chat_id,
                "☀️ <b>Наступило утро.</b>\n\n"
                "Жители снова собираются вместе, чтобы понять, кому можно доверять."
            )
            return

        # VOTE
        if action == "vote":
            if not game["started"]:
                bot.answer_callback_query(call.id, "Игра ещё не началась.")
                return

            game["phase"] = "vote"
            update_panel(chat_id)
            bot.answer_callback_query(call.id, "Голосование открыто.")
            bot.send_message(
                chat_id,
                "🗳 <b>Время голосования.</b>\n\n"
                "Жители должны решить, кого изгнать сегодня."
            )
            return

        # END GAME
        if action == "endgame":
            if not game["started"] and game["phase"] == "registration":
                bot.answer_callback_query(call.id, "Игра ещё не начиналась.")
                return

            bot.answer_callback_query(call.id, "Игра завершена.")
            bot.send_message(
                chat_id,
                "🏁 <b>Игра окончена.</b>\n\n"
                "Город снова затих.\n"
                "Когда будете готовы — запустите новую регистрацию командой /start"
            )

            try:
                old_panel = game["panel_message_id"]
                bot.edit_message_reply_markup(chat_id, old_panel, reply_markup=None)
            except Exception:
                pass

            del games[chat_id]
            return

    except Exception as e:
        try:
            bot.answer_callback_query(call.id, "Произошла ошибка.")
        except Exception:
            pass
        print("Callback error:", e)


@bot.message_handler(commands=["players"])
def players_command(message):
    chat_id = message.chat.id

    if chat_id not in games:
        bot.reply_to(message, "Сейчас в этом чате нет активной игры.")
        return

    bot.reply_to(
        message,
        f"<b>Участники:</b>\n{get_players_text(chat_id)}"
    )


@bot.message_handler(commands=["roles"])
def roles_command(message):
    chat_id = message.chat.id

    if chat_id not in games:
        bot.reply_to(message, "Сейчас в этом чате нет активной игры.")
        return

    game = games[chat_id]
    if not game["started"]:
        bot.reply_to(message, "Игра ещё не началась.")
        return

    if not is_admin(chat_id, message.from_user.id):
        bot.reply_to(message, "Эта команда только для админа/ведущего.")
        return

    lines = ["<b>Роли игроков:</b>"]
    for user_id, role in game["roles"].items():
        player = game["players"].get(user_id, {})
        name = player.get("name", str(user_id))
        lines.append(f"— {name}: {role}")

    bot.reply_to(message, "\n".join(lines))


print("Бот запущен...")
bot.infinity_polling(skip_pending=True)