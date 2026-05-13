import asyncio
from datetime import datetime as dt
from zoneinfo import ZoneInfo

from aiogram import Bot

from storage import birthdays


async def birthday_reminder_loop(bot: Bot) -> None:
    tz = ZoneInfo("Asia/Vladivostok")
    sent_today: set[tuple[int, str, int]] = set()
    last_day: str | None = None

    while True:
        try:
            now = dt.now(tz)
            hour = now.hour
            today = now.strftime("%d.%m")

            if last_day != today:
                sent_today.clear()
                last_day = today

            print(f"Checking birthdays... ({today} {hour}:00 {tz.key})", flush=True)

            # Send only in these hours (local time)
            if hour in (9, 14, 19):
                # Copy keys to avoid "dictionary changed size during iteration"
                for user_id in list(birthdays.keys()):
                    user_birthdays = birthdays.get(user_id) or {}
                    today_birthdays = [
                        name for name, date in user_birthdays.items() if date == today
                    ]
                    if not today_birthdays:
                        continue

                    reminder_key = (user_id, today, hour)
                    if reminder_key in sent_today:
                        continue

                    text = f"Сегодня день рождения у: {', '.join(today_birthdays)}"
                    await bot.send_message(chat_id=user_id, text=text)
                    sent_today.add(reminder_key)
        except Exception as e:
            print(
                f"birthday_reminder_loop error: {type(e).__name__}: {e}",
                flush=True,
            )

        # Check every minute so you don't wait an hour to see it work
        await asyncio.sleep(60)

