import unittest
from unittest.mock import Mock, patch
from bot import Bot,parse

class Stars(unittest.TestCase):
    def setUp(self):
        self.api=Mock()
        self.bot=Bot(self.api,"Astra36bot",":memory:")
        self.addCleanup(self.bot.db.close)
        self.msg={"date":100,"chat":{"id":1,"type":"private"},"from":{"id":1}}
        self.p=dict(currency="XTR",total_amount=79,invoice_payload="astra1:1:7",telegram_payment_charge_id="A")

    def test_prices(self):
        self.assertEqual(parse(".подписка","bot"),"subscribe")
        for d,price in [(7,79),(30,149),(90,239)]:
            self.bot.private(1,f"buy:{d}")
            invoice=self.api.call_args.kwargs
            self.assertEqual(invoice["prices"][0]["amount"],price)
            q={"id":"x","from":{"id":1},"currency":invoice["currency"],"invoice_payload":invoice["payload"],"total_amount":price}
            for change in [{},{"currency":"USD"},{"total_amount":1},{"from":{"id":2}}]:
                self.bot.handle({"pre_checkout_query":q|change})
                self.assertEqual(self.api.call_args.kwargs["ok"],not change)

    @patch("bot.now",return_value=100)
    def test_credit(self,clock):
        def send(p,key="successful_payment"):
            self.bot.handle({"message":self.msg|{key:p}})
        send(self.p|{"total_amount":1})
        self.assertFalse(self.bot.active(1))
        send(self.p)
        send(self.p)
        self.assertEqual(self.bot.until(1),100+7*86400)
        send(self.p|{"telegram_payment_charge_id":"B"})
        self.assertEqual(self.bot.until(1),100+14*86400)
        send(self.p,"refunded_payment")
        send(self.p)
        clock.return_value=100+7*86400
        self.assertFalse(self.bot.active(1))

    def test_gate(self):
        self.bot.private(1,"eye")
        self.assertIn("79 ⭐",self.api.call_args.kwargs["reply_markup"]["inline_keyboard"][0][0]["text"])
        self.bot.refresh=Mock(return_value=1)
        self.bot.card=Mock()
        from bot import now
        self.bot.business(self.msg|{"date":now(),"business_connection_id":"x","chat":{"id":2,"type":"private"},"text":".глаз чат"})
        self.bot.card.assert_not_called()
        self.assertEqual(self.api.call_args.kwargs["chat_id"],1)

    def test_owner(self):
        self.bot.owner_id=1
        self.assertTrue(self.bot.active(1))
        self.assertFalse(self.bot.active(2))
        self.assertTrue(self.bot.gate(1,"start"))
        self.api.assert_not_called()
        for action in ("subscribe","buy:7"):
            self.bot.private(1,action)
            self.assertIn("Безлимит",self.api.call_args.kwargs["text"])
        self.bot.handle({"pre_checkout_query":dict(self.p,id="x",**{"from":{"id":1}})})
        self.assertFalse(self.api.call_args.kwargs["ok"])
