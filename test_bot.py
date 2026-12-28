from bot import BLOOM_URL
import unittest
from bot import parse,CARDS,MEDIA
from bot import APIError
from unittest.mock import patch
from bot import Bot, now, COMMANDS

@patch("builtins.print",lambda *args,**kwargs:None)
class Tests(unittest.TestCase):
    def setUp(self):
        self.requests = []
        self.link = dict(id="A",user=dict(id=10),rights=dict(can_reply=True),is_enabled=True)
        self.bot = Bot(self.telegram,"Astra36bot",":memory:")
        self.fail_once=False
        self.bot.handle({"business_connection":self.link})
        self.addCleanup(self.bot.db.close)

    def telegram(self,method,**options):
        self.requests.append((method,options))
        if method=="getChatMember":
            return {"status":"member"}
        if method=="getBusinessConnection":
            return self.link
        if method=="editMessageText" and self.fail_once:
            self.fail_once=False
            raise APIError(method,400)
        if method=="sendMessage":
            return {"message_id":100}
        return {}

    def message(self,uid=20,text=".heart",**extra):
        msg = {"message_id":42,"business_connection_id":"A","chat":{"id":20,"type":"private"},
               "from":{"id":uid,"first_name":"Юля"},"date":now(),"text":text}
        self.bot.handle({"business_message":msg|extra})

    def sent(self):
        return [d for op,d in self.requests if op=="sendMessage" and "business_connection_id" in d]

    def prepare(self):
        self.message()
        self.bot.private(10,"to:retro:0")
        pick = self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]
        self.bot.private(10,pick)
        return self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"]

    def test_secret(self):
        from bot import BLOOM_URL
        self.message(20, ".секрет")
        self.assertFalse(self.requests)
        self.message(10, ".кое-что важное")
        method,opt=self.requests[-1]
        self.assertEqual(method,"editMessageText")
        self.assertEqual(opt["text"],"<i>кое-что важное</i> 🤍")
        self.assertEqual(opt["reply_markup"]["inline_keyboard"][0][0]["url"],"https://t.me/Astra36bot?start=secret")
        self.bot.handle({"message":{"from":{"id":10},"chat":{"id":10,"type":"private"},
                                    "date":now(),"text":"/start secret"}})
        keyboard=self.requests[-1][1]["reply_markup"]["inline_keyboard"]
        self.assertEqual(keyboard[0][0]["web_app"]["url"],BLOOM_URL.rstrip("/")+"/secret.html")
        self.assertEqual(len(keyboard),1)

    def test_bloom(self):
        from bot import BLOOM_URL
        self.message(20, ".для тебя")
        self.assertFalse(self.requests)
        self.message(10, ".для тебя")
        method,options=self.requests[-1]
        self.assertEqual(method,"editMessageText")
        self.assertEqual(options["message_id"],42)
        self.assertEqual(options["business_connection_id"],"A")
        self.assertEqual(options["text"],"<i>для тебя</i> 🌸")
        self.assertEqual(options["reply_markup"]["inline_keyboard"],[[dict(text="Открыть",url="https://t.me/Astra36bot?start=bloom")]])
        self.bot.private(10,"bloom")
        keyboard=self.requests[-1][1]["reply_markup"]["inline_keyboard"]
        self.assertEqual(keyboard[0][0]["web_app"]["url"],BLOOM_URL)
        self.assertEqual(len(keyboard),1)
        self.bot.private(10,"send")
        self.bot.private(10,self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"])
        for _ in range(2):
            self.bot.private(10,self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["callback_data"])
        self.assertEqual(len(self.sent()),1)
        self.assertEqual(self.sent()[0]["chat_id"],20)
        self.assertEqual(self.sent()[0]["reply_markup"],options["reply_markup"])

    def test_bloom_deep_link(self):
        from bot import BLOOM_URL
        self.bot.handle({"message":{"from":{"id":11},"chat":{"id":11,"type":"private"},
                                    "date":now(),"text":"/start bloom"}})
        self.assertEqual(self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["web_app"]["url"],BLOOM_URL)
        with patch.object(self.bot,"api",return_value={"has_main_web_app":True}):
            self.assertEqual(self.bot.bloom_link(),"https://t.me/Astra36bot?startapp=bloom")

    def test_bloom_fallback(self):
        self.fail_once=True
        self.message(10,".цветок")
        self.assertEqual(len(self.sent()),1)
        self.assertNotIn("message_id",self.sent()[0])

    def test_one_time_and_isolation(self):
        confirm = self.prepare()
        self.bot.private(20,confirm)
        self.assertFalse(self.sent())
        self.bot.private(10,confirm)
        self.bot.private(10,confirm)
        self.assertEqual(len(self.sent()),1)

    def test_cancel(self):
        confirm = self.prepare()
        self.bot.private(10,confirm.replace("ok:","cancel:"))
        self.bot.private(10,confirm)
        self.assertFalse(self.sent())

    def test_timeout(self):
        confirm = self.prepare()
        self.bot.sql("UPDATE chats SET ts=ts-86401")
        self.bot.expire()
        self.bot.private(10,confirm)
        self.assertFalse(self.sent())
        self.assertFalse(list(self.bot.sql("SELECT * FROM chats")))

    def test_revoked(self):
        confirm = self.prepare()
        self.link["rights"]["can_reply"] = False
        self.bot.private(10,confirm)
        self.message(10)
        self.assertFalse(self.sent())
        self.assertFalse(list(self.bot.sql("SELECT * FROM chats")))

    def test_gate(self):
        self.unavailable=False
        msg={"chat":{"id":10,"type":"private"},"from":{"id":10},"date":now(),"text":"/start retro"}
        def mock(method,**opts):
            if method=="getChatMember":
                if opts["chat_id"]=="@VegasRateChat":
                    return {"status":"restricted","is_member":True}
                if self.unavailable:
                    raise APIError(method,400)
                return {"status":"left"}
            return self.telegram(method,**opts)
        with patch.object(self.bot,"api",mock):
            self.bot.handle({"message":msg})
            gate=self.requests[-1][1]
            self.assertIn("VegasRateChannel",gate["text"])
            action=gate["reply_markup"]["inline_keyboard"][-1][0]["callback_data"]
            self.assertEqual(action,"check:retro")
            self.unavailable=True
            self.bot.handle({"message":msg})
            self.assertIn("не удалось",self.requests[-1][1]["text"].lower())
            self.assertEqual(self.requests[-1][0],"editMessageText")
            self.assertNotIn("Подписаться на канал",str(self.requests[-1]))
            self.bot.handle({"my_chat_member":{"chat":{"id":-1004470431772},"new_chat_member":{"status":"administrator"}}})
            self.assertEqual(self.bot.sql("SELECT checked FROM waiting").fetchone(),(0,))
        self.bot.handle({"callback_query":{"message":msg|{"message_id":33},"from":{"id":10},"data":action,"id":"a"}})
        rows=self.requests[-1][1]["reply_markup"]["inline_keyboard"]
        self.assertEqual(len(rows),1)
        self.assertTrue(rows[0][0]["web_app"]["url"].endswith("retro.html"))

    def test_inaccessible_lists(self):
        def api(method,**opts):
            if method=="getChatMember":
                raise APIError(method,400)
            if method=="getChatAdministrators":
                return [{"user":{"id":10},"status":"creator"}]
            return self.telegram(method,**opts)
        with patch.object(self.bot,"api",api):
            self.assertTrue(self.bot.gate(10,"start"))
            self.assertFalse(self.bot.gate(20,"start"))
            self.assertNotIn("Осталось присоединиться",self.requests[-1][1]["text"])

    def test_auto_unlock(self):
        joined=set()
        def api(method,**opts):
            if method=="getChatMember":
                return {"status":"member" if opts["chat_id"] in joined else "left"}
            return self.telegram(method,**opts)
        def event(cid):
            self.bot.handle({"chat_member":{"chat":{"id":cid},"new_chat_member":{"user":{"id":10}}}})
        with patch.object(self.bot,"api",api):
            self.bot.handle({"message":{"chat":{"id":10,"type":"private"},"from":{"id":10},"date":now(),"text":"/start retro"}})
            joined.add("@VegasRateChat")
            event(-1004484035813)
            self.assertEqual(len(self.requests),1)
            joined.add("@VegasRateChannel")
            event(-1004470431772)
            self.assertEqual(self.requests[1],("deleteMessage",{"chat_id":10,"message_id":100}))
            self.assertIn("retro.html",str(self.requests[2]))
            event(-1004470431772)
            self.assertEqual(len(self.requests),3)

    def test_private(self):
        self.bot.handle({"message":{"chat":{"id":10,"type":"private"},"from":{"id":10},"date":now(),"text":"/start"}})
        self.assertEqual(self.requests[-1][0],"sendMessage")
        self.bot.handle({"callback_query":{"id":"xx","message":{"message_id":11,"chat":{"id":10,"type":"private"}},"from":{"id":10},"data":"fav:heart"}})
        self.assertEqual(self.requests[-1][0],"sendMessage")

    def test_catalog(self):
        self.assertEqual(set(CARDS),{"retro","secret","bloom","eye","red","bouquet"})
        for cmd in [".люблю тебя",".салют","/heart",".рандом"]:
            self.message(10,cmd)
        self.assertFalse(self.requests)
        for cmd in ["commands","send","help","save","status","start"]:
            self.bot.private(10,cmd)
        self.assertEqual(parse(".сердечко","bot"),"secret")
        self.assertEqual(parse(".блум","bot"),"bloom")

    def test_only_open_from_links(self):
        for key in CARDS:
            self.bot.handle({"message":{"chat":{"id":20,"type":"private"},"from":{"id":20},"date":now(),"text":"/start "+key}})
            rows=self.requests[-1][1]["reply_markup"]["inline_keyboard"]
            self.assertEqual([b["text"] for row in rows for b in row],["Открыть"])
            self.assertIn("web_app",rows[0][0])

    def test_chat_buttons(self):
        for text,key in [(".букет чат","bouquet"),(".рипер чат","retro"),(".глаз","eye"),(".красный глаз чат","red")]:
            self.message(10,text)
            method,opt=self.requests[-1]
            self.assertEqual(method,"editMessageText")
            self.assertEqual(opt["reply_markup"]["inline_keyboard"],[[dict(text="Открыть",url="https://t.me/Astra36bot?start="+key)]])

    def test_telegram_direct_links(self):
        with patch.object(self.bot,"api",return_value={"has_main_web_app":True}):
            for key in CARDS:
                self.assertEqual(self.bot.bloom_link(key),"https://t.me/Astra36bot?startapp="+("bouquet10" if key=="bouquet" else key))
        self.message(10,".букет чат")
        self.assertEqual(self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["url"],"https://t.me/Astra36bot?startapp=bouquet10")
        self.message(10,".глаз чат")
        self.assertEqual(self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["url"],"https://t.me/Astra36bot?startapp=eye")

    def test_retro(self):
        self.message(10,".синий экран")
        self.assertEqual(self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["url"],"https://t.me/Astra36bot?start=retro")
        self.bot.private(10,"retro")
        self.assertTrue(self.requests[-1][1]["reply_markup"]["inline_keyboard"][0][0]["web_app"]["url"].endswith("/retro.html"))

    def test_save(self):
        for kind,method in MEDIA.items():
            data={"file_id":"good","width":99,"height":99}
            if kind=="photo":
                data=[data,{"file_id":"small","width":1,"height":1}]
            src={"chat":{"id":20},kind:data}
            self.message(10,"класс!",reply_to_message=src)
            self.assertEqual(self.requests[-1],(method,{"chat_id":10,kind:"good"}))

    def test_reply_without_text(self):
        src={"chat":{"id":20},"photo":[{"file_id":"photo-id"}]}
        self.message(10,"",sticker={"file_id":"sticker"},reply_to_message=src)
        self.assertEqual(self.requests[-1],("sendPhoto",{"chat_id":10,"photo":"photo-id"}))
        self.message(10,".сохрани",reply_to_message=src)
        self.assertEqual(sum(op=="sendPhoto" for op,_ in self.requests),2)
        self.requests.clear()
        self.message(10,"да",reply_to_message={"chat":{"id":20},"text":"как дела?"})
        self.message(20,"да",reply_to_message=src)
        self.message(10,"да",sender_business_bot={"id":1},reply_to_message=src)
        self.assertFalse(self.requests)
        self.assertEqual(parse(".рипер","bot"),"retro")

    def test_save_guards(self):
        src={"chat":{"id":20},"video":{"file_id":"file"}}
        self.message(20,".сохрани",reply_to_message=src)
        self.assertFalse(self.requests)
        for change in [{"has_protected_content":True},{"business_connection_id":"B"},{"chat":{"id":99}},{"video":{}}]:
            self.message(10,"👍",reply_to_message=src|change)
            self.assertEqual(self.requests[-1][1]["chat_id"],10)
        self.link["is_enabled"]=False
        self.message(10,"класс!",reply_to_message=src)
        self.assertFalse(any(op in MEDIA.values() for op,d in self.requests))

if __name__=="__main__":
    unittest.main()
