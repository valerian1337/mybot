import json

users: dict[int, str] = {}
USERS_FILE = "users.json"
birthdays: dict[int, dict[str, str]] = {}
BIRTHDAYS_FILE = "birthdays.json"

def load_users() -> None:
    global users
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            users.clear()
            users.update({int(user_id): name for user_id, name in data.items()})
    except FileNotFoundError:
        users.clear()


def save_users() -> None:
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, ensure_ascii=False)

def load_birthdays() -> None:
    global birthdays
    try:
        with open(BIRTHDAYS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            birthdays.clear()
            birthdays.update({
                int(user_id): dates for user_id, dates in data.items()
            })
    except FileNotFoundError:
        birthdays.clear()

def save_birthdays() -> None:
    with open(BIRTHDAYS_FILE, "w", encoding="utf-8") as file:
        json.dump(birthdays, file, ensure_ascii=False)
