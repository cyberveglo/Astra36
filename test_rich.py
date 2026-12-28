import unittest
from unittest.mock import Mock
from bot import Telegram,APIError,home,keys,button

class Rich(unittest.TestCase):
    def setUp(self):
        self.api=Telegram("123:"+"a"*32)
        self.api.request=Mock()

    def test_menu(self):
        self.api("sendMessage",chat_id=1,text="⭐ Astra",reply_markup=home())
        call=self.api.request.call_args
        self.assertEqual(call.args,("sendRichMessage",))
        self.assertNotIn("reply_markup",call.kwargs)
        blocks=call.kwargs["rich_message"]["blocks"]
        self.assertEqual(blocks[1]["buttons"][0]["text"][0]["type"],"custom_emoji")
        self.assertIn("web_app",blocks[2]["buttons"][0])
        self.assertEqual(blocks[1]["buttons"][0]["callback_data"],"subscribe")

    def test_rejection(self):
        self.api.request.side_effect=[APIError("editMessageText",400),True]
        self.api("editMessageText",business_connection_id="B",chat_id=1,message_id=2,
                 text="<i>Глаз</i> 🧿",parse_mode="HTML",reply_markup=keys([[{"text":"Открыть","url":"https://t.me/Astra36bot"}]]))
        call=self.api.request.call_args
        self.assertEqual(call.kwargs["business_connection_id"],"B")
        self.assertEqual(call.kwargs["rich_message"]["blocks"][0]["text"],"Глаз 🧿")
        self.assertNotIn("parse_mode",call.kwargs)

    def test_timeout(self):
        self.api.request.side_effect=APIError("sendRichMessage",0)
        with self.assertRaises(APIError):
            self.api("sendMessage",chat_id=1,text="A",reply_markup=keys([[button("30 дней","buy:30")]]))
        self.api.request.assert_called_once()
