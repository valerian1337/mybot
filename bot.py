import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

from handlers.echo import router as echo_router
from handlers.birthday import router as birthday_router
from storage import load_birthdays, load_users
from services.reminders import birthday_reminder_loop

load_dotenv()
token = os.getenv("BOT_TOKEN")


async def start_handler(message: Message) -> None:
    await message.answer("Братух, не шелести, я же не знаю, кто ты там! Пацанов не уважаешь?")


async def main() -> None:
    if not token:
        print("Token not found", flush=True)
        return

    print("Token loaded successfully", flush=True)

    bot = Bot(token=token)
    dp = Dispatcher()

    dp.message.register(start_handler, CommandStart())
    dp.include_router(birthday_router)
    dp.include_router(echo_router)

    load_users()
    load_birthdays()

    asyncio.create_task(birthday_reminder_loop(bot))

    await dp.start_polling(bot)
    
asyncio.run(main())
