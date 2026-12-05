from aiogram.fsm.state import State, StatesGroup

class AddFilmStates(StatesGroup):
    name = State()
    description = State()
    genre = State()
    year = State()
    rating = State()
    actors = State()
    poster = State()

class SearchActorStates(StatesGroup):
    actor = State()

class FilterStates(StatesGroup):
    genre = State()
    year = State()

class DeleteFilmStates(StatesGroup):
    film_id = State()

class EditFilmStates(StatesGroup):
    film_id = State()
    field = State()
    value = State()
