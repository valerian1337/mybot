from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

from storage import save_users, users

router = Router()


async def chiki(message: Message) -> None:
    await message.answer("Чики-брики и в дамки!")


async def echo(message: Message) -> None:
    await message.answer(
        f"Привет, {message.from_user.first_name}\nТы написал: {message.text}"
    )
    users[message.from_user.id] = message.from_user.first_name
    save_users()
    print(users, flush=True)

async def add(message: Message) -> None:
    parts = message.text.split()
    if len(parts) != 3:
        await message.answer("Пожалуйста, введите команду в формате: /add число1 число2")
        return
    try:
        a = int(parts[1])
        b = int(parts[2])
        res = a + b
        await message.answer(f"Результат: {res}")
    except ValueError:
        await message.answer("Пожалуйста, введите корректные числа.")
            

async def users_handler(message: Message) -> None:
    await message.answer(f"Количество пользователей: {len(users)}")
    await message.answer(f"{users}")


router.message.register(users_handler, Command("users"))
router.message.register(chiki, Command("chiki"))
router.message.register(add, Command("add"))
router.message.register(echo, F.text)