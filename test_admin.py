import unittest
from unittest.mock import Mock
from bot import Bot,now,COMMANDS

class Admin(unittest.TestCase):
    def setUp(self):
        self.api=Mock()
        self.b=Bot(self.api,"bot",":memory:",owner_id=10)
        self.addCleanup(self.b.db.close)

    def send(self,text,uid=10,**extra):
        self.b.handle({"message":{"chat":{"type":"private","id":uid},"from":{"id":uid,"username":"TheVeglo"},"date":now(),"text":text,**extra}})

    def test_private(self):
        self.send("/grant 22 30",11)
        self.send("/grant 22 30",forward_origin={"type":"user"})
        self.send("/grant 22 30",chat={"type":"group","id":10})
        self.send("/stats",11)
        self.api.assert_not_called()
        self.assertFalse(self.b.active(22))
        self.assertNotIn("admin",[c["command"] for c in COMMANDS])
        self.send(".админ")
        self.assertIn("/stats",self.api.call_args.kwargs["text"])

    def test_periods(self):
        self.b.sql("INSERT INTO stars VALUES('charge',22,?,7,0)",(now(),))
        end=self.b.until(22)
        self.send("/grant 22 30")
        self.assertEqual(self.b.until(22),end+30*86400)
        self.send("/stats")
        self.assertIn("79 ⭐",self.api.call_args.kwargs["text"])
        self.send("/revoke 22")
        self.assertEqual(self.b.until(22),end)
        self.send("/grant 23 -1")
        self.assertFalse(self.b.active(23))

    def test_presence(self):
        self.send("/online 24/7",11)
        self.api.assert_not_called()
        self.send(".онлайн 2 часа")
        self.assertIn("120 мин",self.api.call_args.kwargs["text"])
        self.send("/offline")
        self.assertIn("стоп",self.api.call_args.kwargs["text"])
        self.send("/online")
        self.assertIn("presence:15",str(self.api.call_args.kwargs))
