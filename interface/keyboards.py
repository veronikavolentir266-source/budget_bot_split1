from telebot import types
from core.storage import get_categories


ADD_BUTTON = "➕ Новая категория"
STATS_BUTTON = "📊 Статистика"
BUY_BUTTON = "🛍 Могу ли я себе это позволить?"
LIMIT_BUTTON = "💰 Изменить лимит"


def categories_keyboard(user_id):
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)

    for category in get_categories(user_id):
        keyboard.add(types.KeyboardButton(category))

    keyboard.add(types.KeyboardButton(ADD_BUTTON))
    keyboard.add(types.KeyboardButton(LIMIT_BUTTON))
    keyboard.add(types.KeyboardButton(STATS_BUTTON))
    keyboard.add(types.KeyboardButton(BUY_BUTTON))

    return keyboard