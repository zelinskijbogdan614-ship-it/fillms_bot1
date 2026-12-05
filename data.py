import json
from pathlib import Path

FILE = Path(__file__).with_name("data.json")

def get_films():
    try:
        with FILE.open("r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_films(films):
    with FILE.open("w", encoding="utf-8") as file:
        json.dump(films, file, ensure_ascii=False, indent=4)

def get_film_by_id(film_id):
    for film in get_films():
        if film["id"] == film_id:
            return film
    return None

def add_film(film):
    films = get_films()
    film["id"] = max((item["id"] for item in films), default=0) + 1
    films.append(film)
    save_films(films)
    return film

def delete_film(film_id):
    films = get_films()
    updated = [film for film in films if film["id"] != film_id]
    if len(updated) == len(films):
        return False
    save_films(updated)
    return True

def update_film(film_id, field, value):
    films = get_films()
    for film in films:
        if film["id"] == film_id:
            film[field] = value
            save_films(films)
            return True
    return False