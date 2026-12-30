import unittest
from online import deadline

class Timer(unittest.TestCase):
    def test_deadlines(self):
        def check(value,ts=100):
            return deadline(f"⚡ Команда онлайн — {value}\nДля выполнения нужна запущенная программа. Проверьте Избранное.",ts,99,101)
        self.assertEqual(check("15 мин"),1000)
        self.assertEqual(check("120 мин"),7300)
        self.assertEqual(check("24/7"),float("inf"))
        self.assertEqual(check("стоп"),0)
        self.assertIsNone(check("24/7",98))
        self.assertIsNone(check("1500 мин"))
