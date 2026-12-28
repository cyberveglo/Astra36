"""Public TikTok clips. Never persist links, cookies or video files."""
import re
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HELP = "Пришлите .тт и ссылку на публичное видео TikTok через пробел. Видео появится с плеером там, где вы написали команду, без перекодирования, до 50 МБ. В подключённом чате команду и ссылку видит собеседник."
LIMIT=50_000_000
LINK=re.compile(r"(?i)(?:https?://)?((?:(?:www\.|m\.)?tiktok\.com/(?:@[\w.-]+/video/\d+|t/[\w-]+|v/\d+\.html)|(?:vm|vt)\.tiktok\.com/[\w-]+)/?)(?:[?#]\S*)?")

def parse_tt(text):
    parts=text.strip().split(maxsplit=1)
    if not parts or parts[0].lower() not in ('.тт','.tt','/tt'):
        return None
    match=LINK.fullmatch(parts[1]) if len(parts)>1 else None
    return 'https://'+match[1] if match else ''

def download(url,directory):
    path=Path(directory)/'TikTok.mp4'
    cmd=[sys.executable,'-m','yt_dlp','--ignore-config','--no-cache-dir',
         '--no-playlist','--use-extractors','TikTok,vm.tiktok','--no-progress',
         '--socket-timeout','12','--retries','1','--extractor-retries','1',
         '--max-filesize',str(LIMIT),'-S','res,fps,br',
         '-f',f'best[ext=mp4][protocol=https][filesize<=?{LIMIT}]',
         '-o',str(path),'--',url]
    subprocess.run(cmd,timeout=100,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if not path.exists() or not 0<path.stat().st_size<=LIMIT:
        raise ValueError()
    with path.open('rb') as f:
        if f.read(8)[4:]!=b'ftyp':
            raise ValueError()
    return path

class Downloads:
    def __init__(self,api):
        self.api=api
        self.busy=set()
        self.lock=threading.Lock()

    def start(self,uid,url,peer=None,bid=None):
        if not url:
            return self.api('sendMessage',chat_id=uid,text=HELP)
        with self.lock:
            available=uid not in self.busy and len(self.busy)<2
            if available:
                self.busy.add(uid)
        if not available:
            return self.api('sendMessage',chat_id=uid,text='Загрузка уже идёт. Попробуйте немного позже.')
        threading.Thread(target=self.worker,args=(uid,url,peer,bid),daemon=True).start()

    def worker(self,uid,url,peer=None,bid=None):
        mid=None
        error='Не удалось скачать ролик. Проверьте, что ссылка ведёт на публичное видео TikTok и есть версия до 50 МБ.'
        try:
            if bid is None:
                mid=self.api('sendMessage',chat_id=uid,text='Скачиваю TikTok в лучшем доступном качестве…')['message_id']
            with tempfile.TemporaryDirectory() as folder:
                path=download(url,folder)
                error='Telegram не принял файл. Попробуйте ещё раз позже.'
                target={'chat_id':uid} if bid is None else {'chat_id':peer,'business_connection_id':bid}
                self.api('sendVideo',video=path,supports_streaming=True,**target)
            error=None
        except Exception as exc:
            print('TikTok:',type(exc).__name__,flush=True)
        finally:
            with self.lock:
                self.busy.discard(uid)
            if bid is not None and error:
                try:
                    self.api('sendMessage',chat_id=uid,text=error)
                except Exception:
                    pass
            if mid:
                try:
                    if error:
                        self.api('editMessageText',chat_id=uid,message_id=mid,text=error)
                    else:
                        self.api('deleteMessage',chat_id=uid,message_id=mid)
                except Exception:
                    pass
