import os, threading, urllib.parse, urllib.request
from http.server import HTTPServer, BaseHTTPRequestHandler

import botpy
from botpy.message import GroupMessage, Message

API_URL = os.getenv("API_URL", "https://nova.lovess.eu.cc/qq/cmd")
API_KEY = os.getenv("API_KEY", "")
APPID = os.getenv("APPID", "1906734963")
SECRET = os.getenv("SECRET", "")


def call_api(text: str, openid: str) -> str:
    q = urllib.parse.urlencode({"k": API_KEY, "text": text, "from": openid})
    url = API_URL + "?" + q
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "qqbot-render"})
        with urllib.request.urlopen(req, timeout=15) as r:
            return r.read().decode("utf-8", "ignore")[:1800]
    except Exception as e:
        return "后端请求失败：" + str(e)


def openid_of(msg):
    a = getattr(msg, "author", None)
    for attr in ("member_openid", "user_openid", "id"):
        v = getattr(a, attr, None)
        if v:
            return str(v)
    return ""


class Client(botpy.Client):
    async def on_group_at_message_create(self, message: GroupMessage):
        txt = (message.content or "").strip()
        reply = call_api(txt, openid_of(message))
        try:
            await message.reply(content=reply)
        except Exception:
            await self.api.post_group_message(
                group_openid=message.group_openid,
                msg_type=0,
                msg_id=message.id,
                content=reply,
            )

    async def on_c2c_message_create(self, message: Message):
        txt = (message.content or "").strip()
        reply = call_api(txt, openid_of(message))
        try:
            await message.reply(content=reply)
        except Exception:
            await self.api.post_c2c_message(
                openid=openid_of(message),
                msg_type=0,
                msg_id=message.id,
                content=reply,
            )


class Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"qqbot alive")

    def do_HEAD(self):
        self.send_response(200)
        self.end_headers()

    def log_message(self, *a):
        pass


def serve():
    port = int(os.getenv("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), Health).serve_forever()


if __name__ == "__main__":
    threading.Thread(target=serve, daemon=True).start()
    intents = botpy.Intents(public_messages=True, group_at_message=True, c2c_message=True)
    client = Client(intents=intents)
    client.run(appid=APPID, secret=SECRET)
