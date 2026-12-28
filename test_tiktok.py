from unittest import TestCase
from unittest.mock import Mock,patch
from pathlib import Path
import tiktok
from bot import Bot,now

class Tests(TestCase):
    def test_links(self):
        for host,path in [('vm','Z345'),('vt','Z7'),('www','@name/video/123'),('www','t/ZX')]:
            url=f'https://{host}.tiktok.com/{path}'
            self.assertEqual(tiktok.parse_tt('.тт '+url+'?share=1'),url)
        for link in ('https://localhost/','https://vm.tiktok.com.evil/a','https://www.tiktok.com/@user','file:///tmp/x'):
            self.assertEqual(tiktok.parse_tt('.тт '+link),'')
    def test_routes(self):
        b=Bot(Mock(),'Astra36bot',':memory:')
        b.active=lambda uid:True
        self.addCleanup(b.db.close)
        b.downloads.start=Mock()
        b.refresh=Mock(return_value=10)
        b.gate=Mock(return_value=True)
        url='https://vt.tiktok.com/Z123'
        msg={'date':now(),'chat':{'type':'private','id':20},'from':{'id':20},'text':'.тт '+url}
        b.business(dict(msg,business_connection_id='A'))
        b.downloads.start.assert_not_called()
        b.business(dict(msg,business_connection_id='A')|{'from':{'id':10}})
        b.downloads.start.assert_called_once_with(10,url,20,"A")
        b.handle({'message':msg})
        b.downloads.start.assert_called_with(20,url)
    def test_cleanup(self):
        api=Mock(return_value={'message_id':1})
        def fake(url,folder):
            dest=Path(folder)/'test.mp4'
            dest.write_bytes(b'video')
            return dest
        with patch.object(tiktok,'download',fake):
            tiktok.Downloads(api).worker(10,'url')
        self.assertEqual(api.call_args_list[1].args,('sendVideo',))
        self.assertFalse(api.call_args_list[1].kwargs['video'].exists())
    def test_business_video(self):
        api=Mock()
        with patch.object(tiktok,'download',return_value=Path('clip.mp4')):
            tiktok.Downloads(api).worker(10,'url',20,'A')
        api.assert_called_once_with('sendVideo',chat_id=20,business_connection_id='A',
                                    video=Path('clip.mp4'),supports_streaming=True)
    def test_video_upload(self):
        from bot import Telegram
        import tempfile
        with tempfile.TemporaryDirectory() as d,patch('bot.urlopen') as send:
            path=Path(d)/'test.mp4'
            path.write_bytes(b'clip-data')
            send.return_value.__enter__.return_value.read.return_value=b'{"ok":true,"result":{}}'
            Telegram('123:'+30*'x')('sendVideo',chat_id=20,business_connection_id='A',video=path,supports_streaming=True)
            req=send.call_args.args[0]
            self.assertTrue(req.full_url.endswith('/sendVideo'))
            for field in [b'name="video"; filename=',b'clip-data',b'name="business_connection_id"\r\n\r\nA',b'name="chat_id"\r\n\r\n20',b'name="supports_streaming"\r\n\r\ntrue']:
                self.assertIn(field,req.data)
