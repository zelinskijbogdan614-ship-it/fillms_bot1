from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

def main_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="🎬 Переглянути фільми", callback_data="show_films")
    builder.button(text="➕ Додати фільм", callback_data="add_film")
    builder.button(text="🔎 Пошук за актором", callback_data="search_actor")
    builder.button(text="🧰 Фільтрація", callback_data="filter_films")
    builder.adjust(1)
    return builder.as_markup()

def films_keyboard(films):
    builder = InlineKeyboardBuilder()
    for film in films:
        builder.button(text=film["name"], callback_data=f"film_{film['id']}")
    builder.adjust(1)
    return builder.as_markup()

def cancel_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="❌ Скасувати", callback_data="cancel")
    return builder.as_markup()
