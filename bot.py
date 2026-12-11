from core.storage import init_files
from interface.handlers import bot, handle_start, handle_restart, handle_text


bot.register_message_handler(handle_start, commands=["start"])
bot.register_message_handler(handle_restart, commands=["restart"])
bot.register_message_handler(handle_text, content_types=["text"])


init_files()
print("Бот запущен")
bot.infinity_polling()
