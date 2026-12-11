import telebot

from datetime import datetime

from core.storage import get_categories, add_category, add_expense, update_balance, reset_user
from core.storage import purchase_check, set_limit
from core.reports import build_report
from interface.keyboards import ADD_BUTTON, STATS_BUTTON, categories_keyboard
from interface.keyboards import BUY_BUTTON, LIMIT_BUTTON

from config import TOKEN

bot = telebot.TeleBot(TOKEN)

user_state = {}


def send_report(chat_id, user_id, month):

    text, image = build_report(user_id, month)

    if image is not None:
        bot.send_photo(chat_id, image, caption="Расходы за " + month)

    bot.send_message(chat_id, text)


def handle_start(message):

    user_id = message.from_user.id

    user_state.pop(user_id, None)

    if len(get_categories(user_id)) == 0:
        bot.send_message(
            message.chat.id,
            "Привет! Я помогу вести учёт расходов.\n"
            "Для начала создайте свои категории и укажите лимит на месяц для каждой: нажмите кнопку «"
            + ADD_BUTTON + "» внизу",
            reply_markup=categories_keyboard(user_id)
        )
        return

    bot.send_message(
        message.chat.id,
        "Выберите категорию или добавьте новую:",
        reply_markup=categories_keyboard(user_id)
    )


def handle_restart(message):

    user_id = message.from_user.id

    reset_user(user_id)
    handle_start(message)


def handle_text(message):

    user_id = message.from_user.id
    text = message.text.strip()


    if text == LIMIT_BUTTON:

        if len(get_categories(user_id)) == 0:
            user_state.pop(user_id, None)
            bot.send_message(
                message.chat.id,
                "Сначала создайте категорию."
            )
            return

        user_state[user_id] = ("limit_category",)

        bot.send_message(
            message.chat.id,
            "Выберите категорию, для которой хотите установить лимит:",
            reply_markup=categories_keyboard(user_id)
        )
        return


    if text == BUY_BUTTON:

        if len(get_categories(user_id)) == 0:
            user_state.pop(user_id, None)
            bot.send_message(
                message.chat.id,
                "Сначала создайте категорию."
            )
            return

        user_state[user_id] = ("buy_category",)

        bot.send_message(
            message.chat.id,
            "Выберите категорию предполагаемой покупки:",
            reply_markup=categories_keyboard(user_id)
        )
        return



    if text == STATS_BUTTON:

        user_state.pop(user_id, None)

        if len(get_categories(user_id)) == 0:
            bot.send_message(
                message.chat.id,
                "Пока нет категорий. Нажмите «" + ADD_BUTTON +
                "», чтобы создать первую.",
                reply_markup=categories_keyboard(user_id)
            )
            return

        month = datetime.now().strftime("%Y-%m")
        send_report(message.chat.id, user_id, month)
        return


    if text == ADD_BUTTON:

        user_state[user_id] = ADD_BUTTON

        bot.send_message(
            message.chat.id,
            "Введите название новой категории и сумму ее лимита (в рублях) в формате: жилье; 10000"
        )
        return


    if user_state.get(user_id) == ("limit_category",):

        if text not in get_categories(user_id):
            bot.send_message(
                message.chat.id,
                "Выберите существующую категорию."
            )
            return

        user_state[user_id] = ("limit_amount", text)

        bot.send_message(
            message.chat.id,
            f'Установите лимит (в рублях) для категории "{text}":'
        )
        return


    state = user_state.get(user_id)

    if isinstance(state, tuple) and state[0] == "limit_amount":

        try:
            limit = int(text)
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Лимит должен быть целым числом."
            )
            return

        if limit <= 0:
            bot.send_message(
                message.chat.id,
                "Лимит должен быть больше нуля."
            )
            return

        category = state[1]

        set_limit(user_id, category, limit)

        del user_state[user_id]

        bot.send_message(
            message.chat.id,
            f'Новый лимит категории "{category}": {limit} руб.',
            reply_markup=categories_keyboard(user_id)
        )
        return


    if user_state.get(user_id) == ("buy_category",):

        if text not in get_categories(user_id):
            bot.send_message(
                message.chat.id,
                "Выберите существующую категорию."
            )
            return

        user_state[user_id] = ("buy_amount", text)

        bot.send_message(
            message.chat.id,
            "Введите стоимость покупки:"
        )
        return


    state = user_state.get(user_id)

    if isinstance(state, tuple) and state[0] == "buy_amount":

        try:
            amount = int(text)
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Введите целое число рублей."
            )
            return

        if amount <= 0:
            bot.send_message(
                message.chat.id,
                "Сумма должна быть больше нуля."
            )
            return

        category = state[1]

        cat_left = purchase_check(user_id, category, amount)

        if cat_left < 0:
            status = "Вы не можете позволить себе эту покупку."
        else:
            status = "Вы можете позволить себе эту покупку!"

        del user_state[user_id]

        reply = status
        reply += f"\nОстаток категории после покупки: {cat_left} руб."
        reply += "\nПокупка не записана."

        bot.send_message(
            message.chat.id,
            reply,
            reply_markup=categories_keyboard(user_id)
        )
        return

    #  Создание новой категории

    if user_state.get(user_id) == ADD_BUTTON:

        parts = text.rsplit(";", 1)

        if len(parts) != 2:
            bot.send_message(
                message.chat.id,
                "Нужны два значения через точку с запятой, например: жильё; 10000"
            )
            return

        category = parts[0].strip()
        limit_text = parts[1].strip()

        try:
            limit = int(limit_text)
        except ValueError:
            bot.send_message(
                message.chat.id,
                "Лимит должен быть целым числом, например: жильё; 10000"
            )
            return

        if limit <= 0:
            bot.send_message(
                message.chat.id,
                "Лимит должен быть больше нуля. Попробуйте ещё раз:"
            )
            return

        if category.lower() in [c.lower() for c in get_categories(user_id)]:
            bot.send_message(
                message.chat.id,
                "Такая категория уже есть. Введите другую:"
            )
            return

        add_category(user_id, category, limit)

        del user_state[user_id]

        bot.send_message(
            message.chat.id,
            "Категория «" + category + "» добавлена, лимит " +
            str(limit) + " руб.\nВыберите категорию или добавьте новую:",
            reply_markup=categories_keyboard(user_id)
        )
        return

    #  Пользователь нажал на существующую категорию

    if text in get_categories(user_id):

        user_state[user_id] = text

        bot.send_message(
            message.chat.id,
            f'Напишите сумму, потраченную из лимита категории "{text}" (в рублях):'
        )
        return

    #  Категория ещё не выбрана

    if user_id not in user_state:

        bot.send_message(
            message.chat.id,
            "Сначала выберите категорию:",
            reply_markup=categories_keyboard(user_id)
        )
        return

    # Ввод суммы расхода

    try:
        amount = int(text)
    except ValueError:
        bot.send_message(
            message.chat.id,
            "Нужно целое число рублей, например 350. Попробуйте ещё раз:"
        )
        return

    if amount <= 0:
        bot.send_message(
            message.chat.id,
            "Сумма должна быть больше нуля. Попробуйте ещё раз:"
        )
        return

    # Сохраняем расход и обновляем остаток

    category = user_state[user_id]

    add_expense(user_id, category, amount)

    spent, remaining = update_balance(user_id, category, amount)

    del user_state[user_id]

    reply = "Записано: " + category + " - " + str(amount) + " руб."
    reply += "\nПотрачено в категории за месяц: " + str(spent) + " руб."

    if remaining >= 0:
        reply += "\nОстаток лимита категории: " + str(remaining) + " руб."
    else:
        reply += "\nЛимит категории превышен на " + str(-remaining) + " руб."

    bot.send_message(
        message.chat.id,
        reply,
        reply_markup=categories_keyboard(user_id)
    )

    bot.send_message(
        message.chat.id,
        "Выберите следующую категорию:",
        reply_markup=categories_keyboard(user_id)
    )