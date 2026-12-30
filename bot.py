import tiktok
"""Астра. Python 3.10+, только стандартная библиотека."""
import argparse
from http.client import HTTPException
import json
import os
import re
import secrets
import sqlite3
import time
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent

BLOOM_URL = os.getenv("BLOOM_URL","https://cyberveglo.github.io/Astra36/")
CARDS = {"bloom":"для тебя 🌸", "secret":"кое-что важное 🤍", "retro":"Рипер · синий экран 💻","eye":"Ледяной взгляд 🧿","red":"Алый взгляд 🔴","abyss":"Бездна 🌌"}
GALLERY=BLOOM_URL.rstrip("/")+"/gallery.html"
PLANS={7:79,30:149,90:239}
MENU = dict(subscribe="⭐ Подписка и срок доступа",paysupport="Помощь с оплатой",abyss=".бездна — глаз и город",tt="Отправить видео TikTok в этот чат",gallery="Каталог анимаций",eye=".глаз — ледяной взгляд",red=".красный глаз — алый взгляд",bloom=".блум — цветок из букв",secret=".сердечко — сердце из признаний",
            retro=".рипер — синий экран",save="Как сохранить вложение",
            send="Отправить открытку",commands="Список команд",status="Проверить подключение",
            help="Как подключить бота",start="Главное меню")
COMMANDS = [dict(command=k,description=v) for k,v in MENU.items()]
ADMIN_COMMANDS=[dict(command=k,description=v) for k,v in {
    "admin":"Панель владельца","online":"Таймер онлайна","offline":"Остановить онлайн","stats":"Статистика","user":"Проверить доступ по ID",
    "grant":"Добавить подарочные дни","revoke":"Снять подарочные дни"}.items()]
UPDATES = ["pre_checkout_query","message","business_connection","business_message","callback_query","chat_member","my_chat_member"]
SAVE = """В подключённом чате ответьте на фото, видео, кружок или голосовое любым сообщением до удаления. Используйте функцию «Ответить». Копия придёт сюда. Сначала запустите бота и получите согласие отправителя.

Скрытые, защищённые и уже удалённые файлы недоступны."""
WELCOME = """Выберите открытку для просмотра или отправки.

🧿 .глаз  ·  /eye
🌌 .бездна  ·  /abyss
🔴 .красный глаз  ·  /red
🌸 .блум  ·  .для тебя  ·  /bloom
🤍 .сердечко  ·  .секрет  ·  /secret
💻 .рипер  ·  .синий экран  ·  /retro

🎬 .тт ссылка  ·  /tt
📥 Любой ответ на вложение  ·  /save
/status — подключение
/help — инструкция"""
HELP = """В настройках Telegram откройте «Автоматизация чатов» или Telegram Business → «Чат-боты». Подключите @{bot}, выберите чаты и разрешите ответы. Дождитесь входящего сообщения. Окно для ответа действует 24 часа.

Отправьте команду с точкой в подключённый чат или выберите /send и подтвердите получателя.

"""+SAVE
ALIASES = {
    "для тебя":"bloom","для тебя 🌸":"bloom","блум":"bloom","цветок":"bloom","цветочек":"bloom",
    "кое-что важное":"secret","кое что важное":"secret","кое-что важное 🤍":"secret",
    "сердце":"secret","сердечко":"secret","секрет":"secret","секретное сообщение":"secret",
    "бездна":"abyss","фиолетовый глаз":"abyss","глаз":"eye","голубой глаз":"eye","синий глаз":"eye","красный глаз":"red","каталог":"gallery","рипер":"retro","reaper":"retro","синий экран":"retro","ошибка":"retro","винлок":"retro",
    "сохрани":"save","сохранить":"save","сейв":"save","команды":"commands",
    "подписка":"subscribe","помощь":"help","отправить":"send","статус":"status","меню":"start","catalog":"start"
}
MEDIA={"photo":"sendPhoto","video":"sendVideo","video_note":"sendVideoNote","voice":"sendVoice"}

def parse(text,username):
    text=text.strip().lower()
    if not text.startswith((".","/")) or "\n" in text or len(text)>80:
        return ""
    key,sep,mention=text[1:].partition("@")
    if sep and mention!=username.lower():
        return ""
    key=" ".join(key.split()).rstrip("!?.…")
    key=key.removesuffix(" чат")
    return ALIASES.get(key,key if key in MENU else "")

class APIError(Exception):
    def __init__(self, method, code, wait=0):
        self.code, self.wait = code, wait
        super().__init__(f"{method} HTTP {code}")

EMOJI = {
    "⭐":"5435957248314579621","🌸":"5440354006335495210","💜":"5449468596952507859",
    "💻":"5431376038628171216","🧿":"5426900601101374618","❤":"5449505950283078474",
    "🔥":"5420315771991497307","🎬":"5375464961822695044","📥":"5433811242135331842",
    "✅":"5427009714745517609","❌":"5465665476971471368","🚀":"5445284980978621387",
    "💎":"5471952986970267163","✨":"5472164874886846699","⚡":"5431449001532594346",
}
ICONS={"🌌":"💜","🤍":"❤","🔴":"🔥"}
ACTIONS={"ok":"🚀","cancel":"❌","help":"⚡","check":"✅","start":"✨","subscribe":"⭐"}

def rich_text(text,premium):
    if not premium:
        return text
    parts=[]
    for chunk in re.split("(["+"".join(EMOJI)+"".join(ICONS)+"]️?)",text):
        if not chunk:
            continue
        icon=ICONS.get(chunk[0],chunk[0])
        if icon in EMOJI:
            parts.append(dict(type="custom_emoji",custom_emoji_id=EMOJI[icon],
                              alternative_text=icon+("️" if icon in "⭐❤⚡" else "")))
        else:
            parts.append(chunk)
    return parts if len(parts)>1 else parts[0]

def rich_button(item,premium):
    data=item.get("callback_data","")
    action=data.split(":")[0]
    label=item["text"]
    icon=ACTIONS.get(action,"")
    if "web_app" in item or "url" in item:
        icon="🎬" if "web_app" in item or label=="Открыть" else "🚀"
    if action=="buy":
        icon={"buy:7":"⚡","buy:30":"🔥","buy:90":"💎"}.get(data,"")
    if icon and icon not in label:
        label=icon+" "+label
    style="danger" if action=="cancel" else "success" if action in ("ok","check") or data=="buy:30" else "primary"
    return dict(item,text=rich_text(label,premium),style=style)

def rich_payload(params,rows,premium):
    payload=params.copy()
    payload.pop("reply_markup")
    text=payload.pop("text")
    if payload.pop("parse_mode",None)=="HTML":
        text=text.replace("<i>","").replace("</i>","")
    blocks=[dict(type="paragraph",text=rich_text(line,premium)) for line in text.split("\n\n") if line]
    for row in rows:
        blocks.append(dict(type="buttons",align="center",buttons=[rich_button(b,premium) for b in row]))
    return dict(payload,rich_message=dict(blocks=blocks))

class Telegram:
    def __init__(self, token):
        if not re.fullmatch(r"[0-9]+:[\w-]{25,}",token):
            raise SystemExit("Проверьте BOT_TOKEN или файл токена")
        self.base = "https://api.telegram.org/bot" + token + "/"

    def __call__(self, method, **params):
        rows=(params.get("reply_markup") or {}).get("inline_keyboard")
        if rows and method in ("sendMessage","editMessageText"):
            target="sendRichMessage" if method=="sendMessage" else method
            for premium in (True,False):
                try:
                    return self.request(target,**rich_payload(params,rows,premium))
                except APIError as err:
                    # Retry only explicit rejections, never ambiguous network failures.
                    if err.code not in (400,404):
                        raise
                    if err.code==404:
                        break
        return self.request(method,**params)

    def request(self,method,**params):
        if method=="sendVideo" and isinstance(params.get("video"),Path):
            boundary=secrets.token_hex(20)
            path=params.pop("video")
            head="".join(
                f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{json.dumps(value) if isinstance(value,bool) else value}\r\n'
                for key,value in params.items())
            head+=f'--{boundary}\r\nContent-Disposition: form-data; name="video"; filename="TikTok.mp4"\r\nContent-Type: video/mp4\r\n\r\n'
            body=b"".join([head.encode(),path.read_bytes(),f"\r\n--{boundary}--\r\n".encode()])
            req=Request(self.base+method,body,{"Content-Type":"multipart/form-data; boundary="+boundary})
        else:
            req = Request(self.base + method, json.dumps(params).encode(), {"Content-Type":"application/json"})
        try:
            with urlopen(req, timeout=65) as res:
                out = json.load(res)
        except HTTPError as err:
            try:
                out = json.loads(err.read())
            except ValueError:
                raise APIError(method,err.code) from None
            if not isinstance(out,dict):
                raise APIError(method,err.code) from None
        except (OSError, ValueError, HTTPException):
            raise APIError(method,0) from None
        if method=="editMessageText" and out.get("error_code")==400 and "message is not modified" in out.get("description","").lower():
            return True
        if not out.get('ok'):
            raise APIError(method,out.get("error_code",0),out.get("parameters",{}).get("retry_after",0))
        return out["result"]

def configure(api):
    if not api("getMe").get("can_connect_to_business"):
        api("setMySettings",can_connect_to_business=True)
    api("setMyCommands",commands=COMMANDS)
    api("setChatMenuButton",menu_button={"type":"web_app","text":"Анимации","web_app":{"url":GALLERY}})
    api("setMyShortDescription",short_description="Бот создан проектом @VegasRateChannel")
    api("setMyDescription",description="Бот создан проектом @VegasRateChannel")
    print("@" + api("getMe")["username"], "меню проверено:",api("getMyCommands")==COMMANDS, "команд:",len(COMMANDS),flush=True)

def button(label,action):
    return {"text":label,"callback_data":action}

def keys(rows):
    return {"inline_keyboard":rows}

def home():
    return keys([[button("⭐ Подписка","subscribe")],[{"text":"Все анимации","web_app":{"url":GALLERY}}]]+[[button(label,key)] for key,label in CARDS.items()]+
                [[button("📥 Как сохранить","save"),button("Подключение","help")]])

def can_reply(c):
    return c.get("is_enabled") and c.get("rights",{}).get("can_reply",c.get("can_reply",False))

def now():
    return int(time.time())

class Bot:
    def __init__(self,api,username,dbfile,owner_id=None):
        self.owner_id=owner_id
        self.downloads=tiktok.Downloads(api)
        self.has_main_app = False
        self.app_checked = 0
        self.api,self.username = api,username
        self.db = sqlite3.connect(dbfile,isolation_level=None)
        self.sql = self.db.execute
        self.db.executescript("""
            PRAGMA secure_delete=ON;
            CREATE TABLE IF NOT EXISTS stars(charge TEXT PRIMARY KEY,uid INTEGER,ts INTEGER,days INTEGER,refunded INTEGER);
            CREATE TABLE IF NOT EXISTS gifts(uid INTEGER,ts INTEGER,days INTEGER);
            CREATE INDEX IF NOT EXISTS gifts_user ON gifts(uid,ts);
            CREATE INDEX IF NOT EXISTS stars_user ON stars(uid,ts);
            CREATE TABLE IF NOT EXISTS links (bid TEXT PRIMARY KEY, owner INTEGER, enabled INTEGER);
            CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY AUTOINCREMENT,
                bid TEXT, peer INTEGER, label TEXT, ts INTEGER, UNIQUE(bid,peer));
            CREATE TABLE IF NOT EXISTS pending (key TEXT PRIMARY KEY, owner INTEGER,
                name TEXT, chat INTEGER, expires INTEGER);
            CREATE TABLE IF NOT EXISTS waiting (uid INTEGER PRIMARY KEY, mid INTEGER, destination TEXT, ts INTEGER, checked INTEGER);
            CREATE TABLE IF NOT EXISTS state (id INTEGER PRIMARY KEY, offset INTEGER, ts INTEGER);
        """)

    def expire(self):
        self.sql("DELETE FROM waiting WHERE ts<?",(now()-30*86400,))
        self.sql("DELETE FROM chats WHERE ts<=?",(now()-86400,))
        self.sql("DELETE FROM pending WHERE expires<=?",(now(),))

    def connection(self,c):
        bid,owner = c["id"],c["user"]["id"]
        if not can_reply(c):
            self.sql("DELETE FROM chats WHERE bid=?",(bid,))
        if not c.get("is_enabled"):
            self.sql("DELETE FROM links WHERE bid=?",(bid,))
        else:
            self.sql("INSERT OR REPLACE INTO links VALUES(?,?,?)",(bid,owner,int(bool(can_reply(c)))))

    def refresh(self,bid):
        try:
            c = self.api("getBusinessConnection",business_connection_id=bid)
        except APIError as e:
            if e.code not in (400,403):
                raise
            self.connection({"id":bid,"user":{"id":0},"is_enabled":False})
            return None
        self.connection(c)
        if can_reply(c):
            return c["user"]["id"]

    def say(self,uid,text,kb=None):
        opts = {"reply_markup":kb} if kb else {}
        return self.api("sendMessage",chat_id=uid,text=text,**opts)

    def notify(self,uid,text):
        try:
            self.say(uid,text)
        except APIError:
            pass

    def bloom_link(self,card="bloom"):
        if now() - self.app_checked > 15:
            try:
                self.has_main_app = bool(self.api("getMe").get("has_main_web_app"))
                self.app_checked = now()
            except APIError:
                pass
        query = ("startapp=" if self.has_main_app else "start=") + card
        return f"https://t.me/{self.username}?{query}"

    def card(self,peer,bid=None,original=None,card="bloom"):
        title,emoji = CARDS[card].rsplit(" ",1)
        url = BLOOM_URL if card=="bloom" else BLOOM_URL.rstrip("/")+f"/{card}.html"
        # Telegram only supports web_app buttons in direct user-to-bot chats.
        # A regular HTTPS button works on messages sent for a business account.
        if bid:
            rows = [[{"text":"Открыть","url":self.bloom_link(card)}]]
        else:
            rows = [[{"text":"Открыть","web_app":{"url":url}}]]
        payload = dict(chat_id=peer,text=f"<i>{title}</i> {emoji}",parse_mode="HTML",
                       reply_markup=keys(rows))
        if bid:
            payload["business_connection_id"]=bid
        if bid and original:
            try:
                return self.api("editMessageText",message_id=original,**payload)
            except APIError as error:
                if error.code!=400:
                    raise
        return self.api("sendMessage",**payload)

    def save(self,owner,msg):
        src=msg.get("reply_to_message") or {}
        if not src:
            return self.notify(owner,SAVE)
        if (src.get("chat",{}).get("id")!=msg["chat"]["id"]
                or src.get("business_connection_id",msg["business_connection_id"])!=msg["business_connection_id"]
                or src.get("has_protected_content") or src.get("is_paid_post")
                or src.get("chat",{}).get("has_protected_content") or src.get("paid_media")):
            return self.notify(owner,"Копирование этого сообщения недоступно.")
        for field,method in MEDIA.items():
            data=src.get(field)
            if field=="photo" and isinstance(data,list) and data:
                data=max(data,key=lambda f:f.get("width",0)*f.get("height",0))
            if isinstance(data,dict) and data.get("file_id"):
                try:
                    return self.api(method,chat_id=owner,**{field:data["file_id"]})
                except APIError:
                    return self.notify(owner,"Telegram не разрешил сохранить файл или он уже недоступен.")
        self.notify(owner,"Telegram не передал доступное вложение. Одноразовые и удалённые файлы могут быть недоступны.")

    def business(self,msg):
        if (msg["chat"]["type"]!="private" or msg.get("sender_business_bot")
                or msg.get("is_automatic_forward")):
            return
        sender = msg.get("from",{})
        uid = sender.get("id")
        if not uid or sender.get("is_bot"):
            return
        bid,peer = msg["business_connection_id"],msg["chat"]["id"]
        link = self.sql("SELECT owner,enabled FROM links WHERE bid=?",(bid,)).fetchone()
        if not link:
            owner = self.refresh(bid)
        else:
            owner = link[0] if link[1] else None
        if not owner:
            return
        if uid!=owner:
            if uid==peer and msg["date"]>now()-86400:
                label = " ".join(str(sender.get(k,"")) for k in ("first_name","last_name"))
                label = " ".join(label.split())[:42] or str(peer)
                self.sql("""INSERT INTO chats(bid,peer,label,ts) VALUES(?,?,?,?)
                  ON CONFLICT(bid,peer) DO UPDATE SET ts=excluded.ts,label=excluded.label
                  WHERE ts<=excluded.ts""",(bid,peer,label,msg["date"]))
            return
        if peer==owner or abs(now()-msg["date"])>120:
            return
        # A reply can be a sticker, a voice note or any other message without text.
        src=msg.get("reply_to_message") or {}
        media_reply=any(field in src for field in MEDIA)
        indirect=msg.get("forward_origin") or msg.get("via_bot")
        link=None if indirect else tiktok.parse_tt(msg.get("text",""))
        if (link is not None or media_reply) and not self.active(owner):
            return self.plans(owner)
        if link is not None:
            if self.refresh(bid)==owner:
                return self.downloads.start(owner,link,peer,bid)
            return
        key="" if indirect else parse(msg.get("text",""),self.username)
        if key in CARDS and not self.active(owner):
            return self.plans(owner)
        if media_reply or key in CARDS:
            if self.refresh(bid)!=owner:
                return self.notify(owner,"Нет разрешения на ответ. Проверьте /status.")
        if media_reply:
            self.save(owner,msg)
        if key not in CARDS:
            if key in MENU and not (media_reply and key=="save"):
                return self.private(owner,key)
            return
        try:
            return self.card(peer,bid,msg["message_id"],key)
        except APIError as e:
            self.notify(owner,f"Не удалось запустить /{key}. Проверьте права и срок 24 часа. Код {e.code}.")

    def recipients(self,uid,key,page):
        chats = list(self.sql("""SELECT chats.id,label,peer FROM chats JOIN links USING(bid)
            WHERE owner=? AND enabled=1 AND ts>? ORDER BY ts DESC LIMIT 9 OFFSET ?""",
            (uid,now()-86400,page*8)))
        if not chats:
            return self.say(uid,"Пока нет доступных чатов. Подключите бота и дождитесь нового входящего сообщения от собеседника. Проверка — /status.")
        rows = [[button(f"{label} · {peer}",f"pick:{key}:{cid}")] for cid,label,peer in chats[:8]]
        nav = []
        if page:
            nav.append(button("‹ Назад",f"to:{key}:{page-1}"))
        if len(chats)>8:
            nav.append(button("Ещё ›",f"to:{key}:{page+1}"))
        return self.say(uid,"Кому отправить «"+CARDS[key]+"»?",keys(rows+([nav] if nav else [])))

    def lookup(self,uid,cid):
        return self.sql("""SELECT label,peer,bid FROM chats JOIN links USING(bid)
            WHERE chats.id=? AND owner=? AND ts>? AND enabled=1""",(cid,uid,now()-86400)).fetchone()

    def choose(self,uid,key,cid):
        target = self.lookup(uid,cid)
        if not target:
            return self.say(uid,"Чат больше недоступен. Откройте /send.")
        nonce = secrets.token_hex(10)
        self.sql("INSERT INTO pending VALUES(?,?,?,?,?)",(nonce,uid,key,cid,now()+90))
        self.say(uid,f"Отправить «{CARDS[key]}» от вашего имени?\nПолучатель — {target[0]} (ID {target[1]})\nПодтверждение действует 90 секунд.",
                 keys([[button("Отправить","ok:"+nonce),button("Отмена","cancel:"+nonce)]]))

    def confirm(self,uid,nonce,send):
        row = self.sql("SELECT name,chat FROM pending WHERE key=? AND owner=? AND expires>?",
                       (nonce,uid,now())).fetchone()
        if not row:
            return self.say(uid,"Кнопка уже использована или устарела.")
        self.sql("DELETE FROM pending WHERE key=?",(nonce,))
        if not send:
            return self.say(uid,"Отменено.")
        name,cid = row
        if name not in CARDS:
            return self.say(uid,"Эта открытка больше недоступна.",home())
        target = self.lookup(uid,cid)
        if not target or self.refresh(target[2])!=uid:
            return self.say(uid,"Чат недоступен. Проверьте /status.")
        try:
            self.card(target[1],target[2],card=name)
        except APIError as e:
            return self.say(uid,f"Telegram не подтвердил отправку. Проверьте чат и права на ответы. Код {e.code}.")
        self.say(uid,"✓ Открытка отправлена — "+target[0])

    def admin(self,uid,text):
        if not self.owner_id or uid!=self.owner_id:
            return
        cmd,*args=text.split()
        if cmd in ("online","онлайн","offline","оффлайн","офлайн"):
            value=" ".join(args).replace(" ","")
            if cmd in ("offline","оффлайн","офлайн"):
                value="0"
            if not value:
                return self.say(uid,f"⚡ Онлайн · только для владельца\nВыберите срок или напишите .онлайн 45 мин или .онлайн 2ч. Новый таймер заменяет предыдущий.\n\nСначала запустите программу на своём компьютере или VPS. Ваш ID для настройки — {uid}. Подтверждение придёт в Избранное.",
                    keys([[button(label,"presence:"+v) for label,v in row] for row in [
                        [("15 мин","15"),("30 мин","30")],[("1 час","60"),("2 часа","120")],
                        [("8 часов","480"),("24/7","24/7")],[("❌ Остановить","0")]]]+
                        [[{"text":"Настройка","url":"https://github.com/cyberveglo/Astra36/blob/main/ONLINE.md"}]]))
            if value!="24/7":
                match=re.fullmatch(r"([0-9]{1,4})(мин|м|ч|час|часа|часов|h|m)?",value)
                if not match:
                    return self.say(uid,"Напишите /online 15 или /online 2ч.")
                minutes=int(match[1])*(60 if match[2] and match[2][0] in "чh" else 1)
                if minutes>1440:
                    return self.say(uid,"Выберите до 1440 минут или /online 24/7.")
                value=str(minutes)
            duration="стоп" if value=="0" else value if value=="24/7" else value+" мин"
            return self.say(uid,f"⚡ Команда онлайн — {duration}\nДля выполнения нужна запущенная программа. Проверьте Избранное.")
        if cmd in ("admin","админ"):
            return self.say(uid,"💎 Панель владельца\n/online — таймер онлайна\n/stats — подписки и оплаты\n/user ID — проверить доступ\n/grant ID дни — добавить от 1 до 3650 дней\n/revoke ID — убрать подарочные дни, сохранив оплаченные\n\nПример для 30 дней\n/grant 123456789 30",
                            keys([[button("⚡ Онлайн","presence:")],[button("⭐ Статистика","owner_stats")]]))
        if cmd=="stats":
            users=self.sql("SELECT uid FROM stars UNION SELECT uid FROM gifts").fetchall()
            active=sum(self.active(i) for i, in users if i!=uid)
            sales=list(self.sql("SELECT days,count(*) FROM stars WHERE refunded=0 GROUP BY days"))
            total=sum(PLANS[d]*n for d,n in sales)
            links=self.sql("SELECT COUNT(DISTINCT owner) FROM links WHERE enabled=1").fetchone()[0]
            return self.say(uid,f"⭐ Статистика\nАктивные подписки без владельца — {active}\nОплаты без возвратов — {sum(n for _,n in sales)}\nСумма по тарифам — {total} ⭐\nПодключённые бизнес-аккаунты — {links}")
        if (len(args)!=(2 if cmd=="grant" else 1) or not re.fullmatch("[1-9][0-9]{0,15}",args[0])
                or int(args[0])>=2**52):
            return self.say(uid,"Проверьте Telegram ID и формат команды в /admin.")
        target=int(args[0])
        if target==uid:
            return self.say(uid,"У владельца всегда безлимитный доступ.")
        result=""
        if cmd=="grant":
            if not re.fullmatch("[1-9][0-9]{0,3}",args[1]) or int(args[1])>3650:
                return self.say(uid,"Укажите от 1 до 3650 дней.")
            self.sql("INSERT INTO gifts VALUES(?,?,?)",(target,now(),int(args[1])))
            result=f"Добавлено дней — {args[1]}.\n"
        elif cmd=="revoke":
            self.sql("DELETE FROM gifts WHERE uid=?",(target,))
            result="Подарочные дни сняты. Оплаченные периоды сохранены.\n"
        expiry=self.until(target)
        status=time.strftime("Доступ до %d.%m.%Y %H:%M UTC",time.gmtime(expiry)) if expiry>now() else "Нет активной подписки"
        return self.say(uid,f"{result}Telegram ID {target}\n{status}")

    def until(self,uid):
        end=0
        for ts,days in self.sql("""SELECT ts,days FROM stars WHERE uid=? AND refunded=0 UNION ALL SELECT ts,days FROM gifts WHERE uid=? ORDER BY ts""",(uid,uid)):
            end=max(ts,end)+days*86400
        return end

    def active(self,uid):
        return uid==self.owner_id or self.until(uid)>now()

    def plans(self,uid):
        end=self.until(uid)
        status=("Доступ до "+time.strftime("%d.%m.%Y %H:%M UTC",time.gmtime(end))) if end>now() else "Подписка не активна"
        return self.say(uid,"⭐ Подписка Astra\n"+status+"\n\nКоманды бота, отправка анимаций, TikTok и сохранение вложений. Для бизнес-команд подключите бота в Telegram.\n\nРазовая оплата без автосписаний. При продлении дни суммируются. Поддержка — /paysupport.",
            keys([[button(f"{d} дней · {price} ⭐",f"buy:{d}")] for d,price in PLANS.items()]+([[button("Главное меню","start")]] if end>now() else [])))

    def valid(self,uid,p):
        return next((d for d,price in PLANS.items() if p.get("currency")=="XTR"
            and p.get("total_amount")==price and p.get("invoice_payload")==f"astra1:{uid}:{d}"),None)

    def record(self,m):
        refund="refunded_payment" in m
        p=m["refunded_payment" if refund else "successful_payment"]
        uid=m["chat"]["id"]
        days=self.valid(uid,p)
        if not days or m["chat"]["type"]!="private" or m.get("business_connection_id"):
            return
        changed=self.sql("""INSERT INTO stars VALUES(?,?,?,?,?)
            ON CONFLICT(charge) DO UPDATE SET refunded=1
            WHERE excluded.refunded=1 AND stars.refunded=0 AND stars.uid=excluded.uid""",
            (p["telegram_payment_charge_id"],uid,m["date"],days,int(refund))).rowcount
        if changed:
            if refund:
                return self.notify(uid,"Платёж возвращён. Проверить срок — /subscribe.")
            end=time.strftime("%d.%m.%Y %H:%M UTC",time.gmtime(self.until(uid)))
            self.say(uid,f"✅ Оплата получена. Доступ до {end}.",home())

    def private(self,uid,action,mid=None):
        parts = action.split(":")
        cmd = parts[0]
        key = parts[1] if len(parts)>1 else ""
        if cmd=="paysupport":
            return self.say(uid,"Проверьте срок через /subscribe. По вопросам оплаты и возврата обратитесь к администраторам @VegasRateChat в личные сообщения. Не публикуйте чек в чате.")
        if uid==self.owner_id and cmd in ("subscribe","buy"):
            return self.say(uid,"💎 Владелец · Безлимитный доступ навсегда. Оплата не требуется.",keys([[button("Главное меню","start")]]))
        if cmd=="buy" and key in map(str,PLANS):
            title=f"Astra · {key} дней"
            return self.api("sendInvoice",chat_id=uid,title=title,description="Доступ к командам бота. Без автосписаний. Продление добавляет дни к текущему сроку.",
                payload=f"astra1:{uid}:{key}",provider_token="",currency="XTR",
                start_parameter="subscribe",prices=[dict(label=title,amount=PLANS[int(key)])])
        if cmd=="subscribe" or (cmd!="help" and not self.active(uid)):
            return self.plans(uid)
        if cmd=="tt":
            return self.say(uid,tiktok.HELP)
        if cmd=="gallery":
            return self.say(uid,"Каталог анимаций",keys([[{"text":"Открыть","web_app":{"url":GALLERY}}]]))
        if cmd in CARDS:
            return self.card(uid,card=cmd)
        if cmd=="help":
            return self.say(uid,HELP.format(bot=self.username))
        if cmd=="save":
            return self.say(uid,SAVE)
        if cmd=="status":
            links = list(self.sql("SELECT bid FROM links WHERE owner=?",(uid,)))
            active = any(self.refresh(link[0])==uid for link in links)
            if active:
                total = self.sql("""SELECT count(*) FROM chats JOIN links USING(bid)
                    WHERE owner=? AND enabled=1 AND ts>?""",(uid,now()-86400)).fetchone()[0]
                return self.say(uid,f"🟢 Ответы разрешены. Доступных чатов за 24 часа — {total}.\n/send — выбрать анимацию.")
            return self.say(uid,"Ответы недоступны. Подключите бота или переподключите его с правом ответа. Инструкция — /help.")
        if cmd=="to" and key in CARDS and len(parts)==3 and re.fullmatch("[0-9]{1,7}",parts[2]):
            return self.recipients(uid,key,int(parts[2]))
        if cmd=="pick" and key in CARDS and len(parts)==3 and re.fullmatch("[0-9]{1,15}",parts[2]):
            return self.choose(uid,key,int(parts[2]))
        if cmd in ("ok","cancel"):
            return self.confirm(uid,key,cmd=="ok")
        if cmd=="send":
            return self.say(uid,"Выберите открытку.",keys([[button(v,f"to:{k}:0")] for k,v in CARDS.items()]))
        self.say(uid,WELCOME,home())

    def remove_gate(self,uid,mid):
        try:
            self.api("deleteMessage",chat_id=uid,message_id=mid)
        except APIError:
            try:
                self.api("editMessageText",chat_id=uid,message_id=mid,text="✓ Условия выполнены",reply_markup=keys([]))
            except APIError:
                pass

    def recheck(self,uid):
        row=self.sql("SELECT mid,destination FROM waiting WHERE uid=?",(uid,)).fetchone()
        if not row:
            return
        mid,action=row
        self.sql("UPDATE waiting SET checked=? WHERE uid=?",(now(),uid))
        if self.gate(uid,action,mid,automatic=True):
            self.private(uid,action)

    def gate(self,uid,destination,mid=None,automatic=False):
        old=self.sql("SELECT mid FROM waiting WHERE uid=?",(uid,)).fetchone()
        missing=[]
        unavailable=[]
        for name in (() if uid==self.owner_id else ("VegasRateChat","VegasRateChannel")):
            try:
                member=self.api("getChatMember",chat_id="@"+name,user_id=uid)
            except APIError as err:
                # Public groups sometimes expose their administrators but not their members.
                if err.code==400:
                    try:
                        admins=self.api("getChatAdministrators",chat_id="@"+name)
                        if any(m["user"]["id"]==uid and m["status"] in ("administrator","creator") for m in admins):
                            continue
                    except APIError:
                        pass
                unavailable.append("@"+name)
                continue
            status=member.get("status")
            if status not in ("member","administrator","creator") and not (
                    status=="restricted" and member.get("is_member")):
                missing.append("@"+name)
        if not missing and not unavailable:
            self.sql("DELETE FROM waiting WHERE uid=?",(uid,))
            for prompt in {mid,old[0] if old else None}:
                if prompt:
                    self.remove_gate(uid,prompt)
            return True
        if automatic:
            return False
        lines=[]
        if unavailable:
            lines.append("Не удалось проверить подписку в "+" и ".join(unavailable)+". Telegram не предоставил данные об участниках. Если вы уже подписаны, вступать заново не нужно.")
        if missing:
            lines.append("Осталось присоединиться к "+" и ".join(missing)+".")
        lines.append("После вступления бот проверит доступ. Платные тарифы — от 79 ⭐ за 7 дней.")
        text="\n\n".join(lines)
        resume=destination if destination in MENU else "start"
        buttons=[]
        for name,label in [("@VegasRateChat","Вступить в чат"),("@VegasRateChannel","Подписаться на канал")]:
            if name in missing or name in unavailable:
                buttons.append([{"text":label if name in missing else "Открыть "+name,"url":"https://t.me/"+name[1:]}])
        kb=keys(buttons+[[button("Проверить подписку","check:"+resume)]])
        if not mid and old:
            mid=old[0]
        if mid:
            text+="\n\nПроверено в "+time.strftime("%H:%M:%S UTC",time.gmtime())
            try:
                self.api("editMessageText",chat_id=uid,message_id=mid,text=text,reply_markup=kb)
            except APIError as e:
                if e.code!=400:
                    raise
                mid=self.say(uid,text,kb)["message_id"]
        else:
            mid=self.say(uid,text,kb)["message_id"]
        self.sql("INSERT OR REPLACE INTO waiting VALUES(?,?,?,?,?)",(uid,mid,resume,now(),now()))
        if old and old[0]!=mid:
            try:
                self.api("deleteMessage",chat_id=uid,message_id=old[0])
            except APIError:
                pass
        return False

    def handle(self,update):
        if "pre_checkout_query" in update:
            q=update["pre_checkout_query"]
            uid=q["from"]["id"]
            if uid==self.owner_id:
                return self.api("answerPreCheckoutQuery",pre_checkout_query_id=q["id"],ok=False,
                                error_message="У вас уже есть безлимитный доступ.")
            ok=bool(self.valid(uid,q))
            return self.api("answerPreCheckoutQuery",pre_checkout_query_id=q["id"],ok=ok,
                **({} if ok else {"error_message":"Выберите тариф заново через /subscribe."}))
        msg=update.get("message",{})
        if "successful_payment" in msg or "refunded_payment" in msg:
            return self.record(msg)
        if "my_chat_member" in update:
            event=update["my_chat_member"]
            if (event["chat"]["id"] in (-1004484035813,-1004470431772)
                    and event["new_chat_member"]["status"]=="administrator"):
                self.sql("UPDATE waiting SET checked=0")
            return
        if "chat_member" in update:
            event=update["chat_member"]
            if event["chat"]["id"] in (-1004484035813,-1004470431772):
                self.recheck(event["new_chat_member"]["user"]["id"])
            return
        if "business_connection" in update:
            return self.connection(update["business_connection"])
        if "business_message" in update:
            return self.business(update["business_message"])
        cb = update.get("callback_query",{})
        m = cb.get("message") or update.get("message",{})
        chat = m.get("chat",{})
        sender = (cb or m).get("from",{})
        uid = sender.get("id")
        if (chat.get("type")!="private" or not uid or chat.get("id")!=uid
                or sender.get("is_bot") or m.get("business_connection_id")):
            return
        if cb:
            try:
                self.api("answerCallbackQuery",callback_query_id=cb["id"])
            except APIError:
                pass
            action=cb.get("data","")
            if action.startswith("presence:"):
                return self.admin(uid,"online "+action[9:])
            if action=="owner_stats":
                return self.admin(uid,"stats")
            checking=action.startswith("check:")
            if checking:
                action=action[6:]
                if action not in MENU:
                    action="start"
            if self.gate(uid,action,m["message_id"] if checking else None):
                return self.private(uid,action,m["message_id"])
            return
        if now()-m.get("date",0)<600:
            text = m.get("text","").strip()
            if re.match(r"^[./](online|онлайн|offline|офлайн|оффлайн|admin|админ|stats|user|grant|revoke)(?:\s|$)",text.lower()):
                if m.get("forward_origin") or m.get("via_bot"):
                    return
                return self.admin(uid,text[1:].lower())
            link=tiktok.parse_tt(text)
            if link is not None:
                if self.gate(uid,"tt"):
                    if not self.active(uid):
                        return self.plans(uid)
                    return self.downloads.start(uid,link)
                return
            action=text[7:] if text.startswith("/start ") and text[7:] in CARDS else parse(text,self.username)
            if action=="paysupport" or self.gate(uid,action):
                return self.private(uid,action)

    def run(self):
        row = self.sql("SELECT offset FROM state WHERE id=1 AND ts>?",(now()-6*86400,)).fetchone()
        offset = row[0] if row else 0
        delay = 1
        ready = False
        while True:
            self.expire()
            try:
                # Catch a delayed or dropped membership event shortly after /start.
                for uid, in self.sql("SELECT uid FROM waiting WHERE (ts>? AND checked<?) OR checked<? ORDER BY checked LIMIT 3",(now()-600,now()-24,now()-1800)).fetchall():
                    try:
                        self.recheck(uid)
                    except APIError as error:
                        if error.code==403:
                            self.sql("DELETE FROM waiting WHERE uid=?",(uid,))
                        elif error.wait:
                            time.sleep(error.wait)
                updates = self.api("getUpdates",offset=offset,timeout=25,allowed_updates=UPDATES)
                if not ready:
                    print("Telegram polling OK",flush=True)
                    ready = True
                delay = 1
            except APIError as e:
                print(e,flush=True)
                if e.code in (401,404,409):
                    raise SystemExit("Проверьте токен, webhook и другие копии бота.")
                time.sleep(max(delay,e.wait))
                delay = min(32,delay*2)
                continue
            for update in updates:
                # Persist idempotent receipts before acknowledging the update.
                if {"successful_payment","refunded_payment"} & update.get("message",{}).keys():
                    try:
                        self.handle(update)
                    except APIError as e:
                        print(e,flush=True)
                    offset=update["update_id"]+1
                    self.sql("INSERT OR REPLACE INTO state VALUES(1,?,?)",(offset,now()))
                    continue
                # Claim before acting. Never replay an outgoing message after a crash.
                offset = update["update_id"]+1
                self.sql("INSERT OR REPLACE INTO state VALUES(1,?,?)",(offset,now()))
                try:
                    self.handle(update)
                except APIError as e:
                    print(e,flush=True)
                    if e.wait:
                        time.sleep(e.wait)
                except Exception as e:
                    print("Update error",type(e).__name__,flush=True)

def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("--configure",action="store_true",help="Обновить меню и описание при запуске")
    parser.add_argument("--token-file",type=Path)
    args = parser.parse_args()
    token = args.token_file.read_text().strip() if args.token_file else os.getenv("BOT_TOKEN","").strip()
    api = Telegram(token)
    if api("getWebhookInfo")["url"]:
        raise SystemExit("У бота уже есть webhook. Остановите старый сервис перед переходом на polling.")
    if args.configure:
        configure(api)
    me = api("getMe")
    data = Path(os.getenv("BOT_DATA",ROOT/"data"))
    data.mkdir(exist_ok=True,parents=True)
    owner_file=data/"owner_id"
    owner_id=int(owner_file.read_text().strip()) if owner_file.exists() else None
    bot = Bot(api,me["username"],data/f"{me['id']}.sqlite",owner_id=owner_id)
    bot.has_main_app = bool(me.get("has_main_web_app"))
    bot.app_checked = now()
    print("Запущен @"+me["username"],"business:",me.get("can_connect_to_business"),flush=True)
    bot.run()

if __name__=="__main__":
    try:
        main()
    except APIError as error:
        raise SystemExit(str(error))
