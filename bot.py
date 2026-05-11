import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message
from dotenv import load_dotenv

from handlers.echo import router as echo_router
from storage import load_users

load_dotenv()
token = os.getenv("BOT_TOKEN")


async def start_handler(message: Message) -> None:
    await message.answer("Братух, не шелести, я же не знаю, кто ты там! Пацанов не уважаешь?")


if token:
    print("Token loaded successfully", flush=True)
    bot = Bot(token=token)
    dp = Dispatcher()
    print("Dispatcher created", flush=True)
    dp.message.register(start_handler, CommandStart())
    dp.include_router(echo_router)
    load_users()
    asyncio.run(dp.start_polling(bot))
else:
    print("Token not found", flush=True)
