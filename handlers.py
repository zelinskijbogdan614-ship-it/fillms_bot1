from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from data import get_films, get_film_by_id, add_film, delete_film, update_film
from keyboards import main_keyboard, films_keyboard, cancel_keyboard
from states import (
    AddFilmStates, SearchActorStates, FilterStates,
    DeleteFilmStates, EditFilmStates
)

router = Router()

def film_text(film):
    actors = ", ".join(film.get("actors", [])) or "Не вказані"
    return (
        f"🎬 {film['name']} ({film['year']})\\n\\n"
        f"📝 Опис: {film['description']}\\n"
        f"🎭 Жанр: {film['genre']}\\n"
        f"⭐ Рейтинг: {film['rating']}/10\\n"
        f"👥 Актори: {actors}"
    )

async def show_film(message_or_callback, film):
    text = film_text(film)
    poster = film.get("poster", "").strip()
    if isinstance(message_or_callback, CallbackQuery):
        message = message_or_callback.message
        if poster:
            await message.answer_photo(poster, caption=text)
        else:
            await message.answer(text)
        await message_or_callback.answer()
    else:
        if poster:
            await message_or_callback.answer_photo(poster, caption=text)
        else:
            await message_or_callback.answer(text)

@router.message(Command("start"))
async def start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(
        "Привіт! Я MovieBot 🎬\\nОбери потрібну дію в меню або скористайся командами.",
        reply_markup=main_keyboard()
    )

@router.message(Command("films"))
async def films_command(message: Message):
    films = get_films()
    if not films:
        await message.answer("У бібліотеці поки немає фільмів.")
        return
    await message.answer("🎬 Обери фільм:", reply_markup=films_keyboard(films))

@router.callback_query(lambda c: c.data == "show_films")
async def show_films_callback(callback: CallbackQuery):
    films = get_films()
    if not films:
        await callback.message.answer("У бібліотеці поки немає фільмів.")
    else:
        await callback.message.answer("🎬 Обери фільм:", reply_markup=films_keyboard(films))
    await callback.answer()

@router.callback_query(lambda c: c.data.startswith("film_"))
async def film_details(callback: CallbackQuery):
    try:
        film_id = int(callback.data.split("_", 1)[1])
    except (ValueError, IndexError):
        await callback.answer("Некоректний ID.", show_alert=True)
        return
    film = get_film_by_id(film_id)
    if film is None:
        await callback.answer("Фільм не знайдено.", show_alert=True)
        return
    await show_film(callback, film)

# Додавання фільму: бот запитує дані по черзі.
@router.message(Command("add_film"))
@router.callback_query(lambda c: c.data == "add_film")
async def add_film_start(event, state: FSMContext):
    await state.clear()
    await state.set_state(AddFilmStates.name)
    text = "Введи назву фільму:"
    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=cancel_keyboard())
        await event.answer()
    else:
        await event.answer(text, reply_markup=cancel_keyboard())

@router.message(AddFilmStates.name)
async def add_name(message: Message, state: FSMContext):
    if not message.text.strip():
        await message.answer("Назва не може бути порожньою. Спробуй ще раз.")
        return
    await state.update_data(name=message.text.strip())
    await state.set_state(AddFilmStates.description)
    await message.answer("Введи опис фільму:")

@router.message(AddFilmStates.description)
async def add_description(message: Message, state: FSMContext):
    if not message.text.strip():
        await message.answer("Опис не може бути порожнім.")
        return
    await state.update_data(description=message.text.strip())
    await state.set_state(AddFilmStates.genre)
    await message.answer("Введи жанр:")

@router.message(AddFilmStates.genre)
async def add_genre(message: Message, state: FSMContext):
    if not message.text.strip():
        await message.answer("Жанр не може бути порожнім.")
        return
    await state.update_data(genre=message.text.strip())
    await state.set_state(AddFilmStates.year)
    await message.answer("Введи рік випуску (наприклад, 2020):")

@router.message(AddFilmStates.year)
async def add_year(message: Message, state: FSMContext):
    try:
        year = int(message.text)
        if year < 1888 or year > 2100:
            raise ValueError
    except (ValueError, TypeError):
        await message.answer("Введи коректний рік числом (від 1888 до 2100).")
        return
    await state.update_data(year=year)
    await state.set_state(AddFilmStates.rating)
    await message.answer("Введи рейтинг від 0 до 10 (наприклад, 8.5):")

@router.message(AddFilmStates.rating)
async def add_rating(message: Message, state: FSMContext):
    try:
        rating = float(message.text.replace(",", "."))
        if not 0 <= rating <= 10:
            raise ValueError
    except (ValueError, TypeError):
        await message.answer("Рейтинг має бути числом від 0 до 10.")
        return
    await state.update_data(rating=rating)
    await state.set_state(AddFilmStates.actors)
    await message.answer("Введи акторів через кому:")

@router.message(AddFilmStates.actors)
async def add_actors(message: Message, state: FSMContext):
    actors = [actor.strip() for actor in message.text.split(",") if actor.strip()]
    if not actors:
        await message.answer("Вкажи хоча б одного актора.")
        return
    await state.update_data(actors=actors)
    await state.set_state(AddFilmStates.poster)
    await message.answer("Надішли URL постера або напиши - якщо постера немає:")

@router.message(AddFilmStates.poster)
async def add_poster(message: Message, state: FSMContext):
    poster = message.text.strip()
    if poster == "-":
        poster = ""
    if poster and not poster.startswith(("https://", "http://")):
        await message.answer("Потрібне посилання, яке починається з http:// або https://, або введи -.")
        return
    data = await state.get_data()
    data["poster"] = poster
    film = add_film(data)
    await state.clear()
    await message.answer(f"✅ Фільм «{film['name']}» додано!", reply_markup=main_keyboard())

# Пошук за актором.
@router.message(Command("search_by_actor"))
@router.callback_query(lambda c: c.data == "search_actor")
async def search_actor_start(event, state: FSMContext):
    await state.clear()
    await state.set_state(SearchActorStates.actor)
    text = "Введи ім'я актора:"
    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=cancel_keyboard())
        await event.answer()
    else:
        await event.answer(text, reply_markup=cancel_keyboard())

@router.message(SearchActorStates.actor)
async def search_actor_result(message: Message, state: FSMContext):
    actor = message.text.strip().casefold()
    if not actor:
        await message.answer("Введи ім'я актора.")
        return
    found = [
        film for film in get_films()
        if any(actor in name.casefold() for name in film.get("actors", []))
    ]
    await state.clear()
    if found:
        await message.answer("Знайдені фільми:", reply_markup=films_keyboard(found))
    else:
        await message.answer("Фільмів з таким актором не знайдено.", reply_markup=main_keyboard())

# Фільтрація одночасно за жанром і роком.
@router.message(Command("filter"))
@router.callback_query(lambda c: c.data == "filter_films")
async def filter_start(event, state: FSMContext):
    await state.clear()
    await state.set_state(FilterStates.genre)
    text = "Введи жанр (або * для будь-якого жанру):"
    if isinstance(event, CallbackQuery):
        await event.message.answer(text, reply_markup=cancel_keyboard())
        await event.answer()
    else:
        await event.answer(text, reply_markup=cancel_keyboard())

@router.message(FilterStates.genre)
async def filter_genre(message: Message, state: FSMContext):
    await state.update_data(genre=message.text.strip())
    await state.set_state(FilterStates.year)
    await message.answer("Введи рік (або * для будь-якого року):")

@router.message(FilterStates.year)
async def filter_year(message: Message, state: FSMContext):
    year_text = message.text.strip()
    if year_text != "*":
        try:
            year = int(year_text)
        except ValueError:
            await message.answer("Рік має бути числом або *.")
            return
    else:
        year = None
    data = await state.get_data()
    genre = data["genre"].casefold()
    found = [
        film for film in get_films()
        if (genre == "*" or genre in film["genre"].casefold())
        and (year is None or film["year"] == year)
    ]
    await state.clear()
    if found:
        await message.answer("Результати фільтрації:", reply_markup=films_keyboard(found))
    else:
        await message.answer("За цими критеріями фільмів не знайдено.", reply_markup=main_keyboard())

# Видалення фільму за ID.
@router.message(Command("delete_film"))
async def delete_start(message: Message, state: FSMContext):
    await state.set_state(DeleteFilmStates.film_id)
    await message.answer("Введи ID фільму, який потрібно видалити. Подивитися ID можна у data.json:")

@router.message(DeleteFilmStates.film_id)
async def delete_result(message: Message, state: FSMContext):
    try:
        film_id = int(message.text)
    except (ValueError, TypeError):
        await message.answer("ID має бути цілим числом.")
        return
    film = get_film_by_id(film_id)
    if film is None:
        await message.answer("Фільм з таким ID не знайдено.")
        return
    delete_film(film_id)
    await state.clear()
    await message.answer(f"🗑 Фільм «{film['name']}» видалено.", reply_markup=main_keyboard())

# Редагування одного поля фільму.
@router.message(Command("edit_film"))
async def edit_start(message: Message, state: FSMContext):
    await state.set_state(EditFilmStates.film_id)
    await message.answer("Введи ID фільму, який потрібно редагувати:")

@router.message(EditFilmStates.film_id)
async def edit_choose_field(message: Message, state: FSMContext):
    try:
        film_id = int(message.text)
    except (ValueError, TypeError):
        await message.answer("ID має бути цілим числом.")
        return
    if get_film_by_id(film_id) is None:
        await message.answer("Фільм не знайдено. Спробуй інший ID.")
        return
    await state.update_data(film_id=film_id)
    await state.set_state(EditFilmStates.field)
    await message.answer("Що змінити? Введи одне слово: name, description, genre, year, rating, actors")

@router.message(EditFilmStates.field)
async def edit_get_value(message: Message, state: FSMContext):
    field = message.text.strip().lower()
    allowed = {"name", "description", "genre", "year", "rating", "actors"}
    if field not in allowed:
        await message.answer("Невідоме поле. Доступні: name, description, genre, year, rating, actors")
        return
    await state.update_data(field=field)
    await state.set_state(EditFilmStates.value)
    await message.answer("Введи нове значення:")

@router.message(EditFilmStates.value)
async def edit_save(message: Message, state: FSMContext):
    value = message.text.strip()
    data = await state.get_data()
    field = data["field"]
    if not value:
        await message.answer("Значення не може бути порожнім.")
        return
    try:
        if field == "year":
            value = int(value)
            if not 1888 <= value <= 2100:
                raise ValueError
        elif field == "rating":
            value = float(value.replace(",", "."))
            if not 0 <= value <= 10:
                raise ValueError
        elif field == "actors":
            value = [x.strip() for x in value.split(",") if x.strip()]
            if not value:
                raise ValueError
    except ValueError:
        await message.answer("Некоректне значення. Спробуй ще раз.")
        return
    update_film(data["film_id"], field, value)
    await state.clear()
    await message.answer("✅ Інформацію оновлено.", reply_markup=main_keyboard())

@router.callback_query(lambda c: c.data == "cancel")
async def cancel(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.answer("Дію скасовано.", reply_markup=main_keyboard())
    await callback.answer()
