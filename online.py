"""Local Telegram presence timer. Keep the session on the owner's machine."""
import asyncio
import os
import re
import time
from getpass import getpass
from pathlib import Path

BOT = 9016764654
PATTERN = re.compile(r"⚡ Команда онлайн — (стоп|24/7|[0-9]{1,4} мин)\nДля выполнения нужна запущенная программа\. Проверьте Избранное\.")


def deadline(text, sent, started, now):
    match = PATTERN.fullmatch(text)
    if not match or sent < started or not 0 <= now - sent <= 60:
        return None
    value = match[1]
    if value == "стоп":
        return 0
    if value == "24/7":
        return float("inf")
    minutes = int(value.split()[0])
    return sent + minutes * 60 if 1 <= minutes <= 1440 else None


async def run(client, owner):
    from telethon import events, functions
    if (await client.get_me()).id != owner:
        await client.log_out()
        raise SystemExit("ID не совпал с ID владельца. Сеанс закрыт.")
    started = int(time.time()) + 1
    changes = asyncio.Queue()

    @client.on(events.NewMessage(incoming=True, from_users=BOT))
    async def command(event):
        if event.chat_id != BOT or event.fwd_from or not event.is_private:
            return
        end = deadline(event.raw_text, event.date.timestamp(), started, time.time())
        if end is not None:
            changes.put_nowait((end, event.raw_text.splitlines()[0]))

    print("Готово. Откройте /online в @Astra36bot.", flush=True)
    end = 0
    while client.is_connected():
        try:
            delay = max(0, min(40, end-time.time())) if end else None
            end, label = await asyncio.wait_for(changes.get(), delay)
        except asyncio.TimeoutError:
            label = ""
            if time.time() >= end:
                end, label = 0, "Таймер завершён."
        try:
            if end:
                await client(functions.account.UpdateStatusRequest(offline=False))
                if label:
                    label += " · Telegram подтвердил обновление статуса."
            elif label:
                label += " Поддержание онлайна выключено."
        except Exception as exc:
            end = 0
            label = "Таймер остановлен. Ошибка Telegram — " + type(exc).__name__
        if label:
            print(label, flush=True)
            try:
                await client.send_message("me", label)
            except Exception as exc:
                print("Ошибка подтверждения", type(exc).__name__, flush=True)


async def main():
    from telethon import TelegramClient
    os.umask(0o077)
    folder = Path.home()/".astra-presence"
    folder.mkdir(mode=0o700, exist_ok=True)
    owner = int(input("Ваш ID из /online: "))
    api_id = int(input("API ID с my.telegram.org: "))
    api_hash = getpass("API hash: ").strip()
    client = TelegramClient(str(folder/"owner"), api_id, api_hash,
                            device_model="Astra Presence", flood_sleep_threshold=0,
                            sequential_updates=True)
    async with client:
        await run(client, owner)


if __name__ == "__main__":
    asyncio.run(main())
