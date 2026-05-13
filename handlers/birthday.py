from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext
from storage import birthdays, save_birthdays
from datetime import datetime as dt, time
router = Router()

class BirthdayState(StatesGroup):
    waiting_for_name = State()
    waiting_for_date = State()
    waiting_for_delete_number = State()

async def add_birthday_start(message: Message, state: FSMContext) -> None:
    await message.answer("Введи погремуху:")
    await state.set_state(BirthdayState.waiting_for_name)
router.message.register(add_birthday_start, Command("add_birthday"))

async def process_birthday_name(message: Message, state: FSMContext) -> None:
    name = message.text
    await message.answer(f"Запомнил имя: {name}")
    await state.update_data(name=name)
    await message.answer("Теперь введи дату рождения в формате ДД.ММ:")
    await state.set_state(BirthdayState.waiting_for_date)
router.message.register(process_birthday_name, BirthdayState.waiting_for_name)

async def process_birthday_date(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    name = data["name"]
    date = message.text
    try:
        day, month = map(int, date.split("."))
        if not (1 <= day <= 31 and 1 <= month <= 12):
            raise ValueError
    except ValueError:
        await message.answer("Неверный формат даты. Введи дату в формате ДД.ММ.")
        return
    date = f"{day:02d}.{month:02d}"
    user_id = message.from_user.id
    if user_id not in birthdays:
        birthdays[user_id] = {}
    birthdays[user_id][name] = date
    save_birthdays()
    await message.answer(f"Сохранил: {name} — {date}")
    await state.clear()
router.message.register(process_birthday_date, BirthdayState.waiting_for_date)

async def show_birthdays(message: Message) -> None:
    user_id = message.from_user.id

    if not birthdays.get(user_id):
        await message.answer("У тебя пока нет сохранённых дней рождения.")
        return

    text = "Твои дни рождения:\n\n"

    for name, date in birthdays[user_id].items():
        text += f"{name} — {date}\n"

    await message.answer(text)
router.message.register(show_birthdays, Command("birthdays"))

async def delete_birthday_start(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id

    if user_id not in birthdays or not birthdays[user_id]:
        await message.answer("У тебя нет сохранённых дней рождения для удаления.")
        return

    text = "Выбери номер дня рождения для удаления:\n\n"
    for i, (name, date) in enumerate(birthdays[user_id].items(), start=1):
        text += f"{i}. {name} — {date}\n"

    await message.answer(text)
    await state.set_state(BirthdayState.waiting_for_delete_number)
router.message.register(delete_birthday_start, Command("delete_birthday"))

async def process_delete_birthday(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    try:
        number = int(message.text)
        if number < 1 or number > len(birthdays[user_id]):
            raise ValueError
    except ValueError:
        await message.answer("Пожалуйста, введи корректный номер.")
        return

    name_to_delete = list(birthdays[user_id].keys())[number - 1]
    del birthdays[user_id][name_to_delete]
    if not birthdays[user_id]:
        del birthdays[user_id]
    save_birthdays()
    await message.answer(f"Удалён день рождения: {name_to_delete}")
    await state.clear()
router.message.register(
    process_delete_birthday,
    BirthdayState.waiting_for_delete_number
)

async def check_today_birthdays(message: Message) -> None:
    user_id = message.from_user.id
    time = dt.now()
    today = time.strftime("%d.%m")
    today_birthdays = []
    if user_id not in birthdays:
        await message.answer("У тебя пока нет сохранённых дней рождения.")
        return

    for name, date in birthdays[user_id].items():
        if date == today:
            today_birthdays.append(name)

    if today_birthdays:
        await message.answer(f"Сегодня день рождения у: {', '.join(today_birthdays)}")
    else:
        await message.answer("Сегодня нет дней рождения.")
router.message.register(check_today_birthdays, Command("today_birthdays"))

def get_today_birthdays(user_id: int) -> list[str]:
    time = dt.now()
    today = time.strftime("%d.%m")
    today_birthdays = []
    if user_id not in birthdays:
        return []
    
    for name, date in birthdays[user_id].items():
        if date == today:
            today_birthdays.append(name)
    return today_birthdays

async def next_birthdays(message: Message) -> None:
    user_id = message.from_user.id
    if user_id not in birthdays:
        await message.answer("У тебя пока нет сохранённых дней рождения.")
        return
    now = dt.now()
    upcoming_birthdays = []
    for name, date in birthdays[user_id].items():
        birthday_this_year = dt.strptime(date + f".{now.year}", "%d.%m.%Y")
        if birthday_this_year.date() < now.date():
            birthday_this_year = birthday_this_year.replace(year=now.year + 1)

        days_left = (birthday_this_year.date() - now.date()).days
        upcoming_birthdays.append((days_left, name, date))
    upcoming_birthdays.sort()
    text = "Ближайшие дни рождения:\n\n"
    for days_left, name, date in upcoming_birthdays[:5]:
        text += f"{name} — {date}, осталось {days_left} дней\n"
    await message.answer(text)
router.message.register(next_birthdays, Command("next_birthdays"))