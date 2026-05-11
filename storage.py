import json

users: dict[int, str] = {}
USERS_FILE = "users.json"


def load_users() -> None:
    global users
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            users.update(data)
    except FileNotFoundError:
        users = {}


def save_users() -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False)
