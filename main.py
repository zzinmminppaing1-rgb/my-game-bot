import urllib.request
import json
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

# --- (၁) မင်းရဲ့ Key နဲ့ Bot Setting အပိုင်း ---
GEMINI_API_KEY = ":AAGf3pH5pVW_mpT0VDpzWqKkcJvIq0vdbxU"
TELEGRAM_BOT_TOKEN = "8950352741:AAF13dnp6irh3LNP_kFuxERU78J4XQ7xbqI"

GAME_AGENT_PROMPT = (
    "မင်းက Slot Game တွေနဲ့ အွန်လိုင်းဂိမ်းတွေကို အထူးကျွမ်းကျင်တဲ့ Game Agent AI Bot တစ်ကောင် ဖြစ်တယ်။ "
    "မင်းရဲ့နာမည်က 'Taw Win Game Agent' ဖြစ်တယ်။ User တွေကို အရမ်းယဉ်ကျေးပျူငှာစွာနဲ့ 'သားကြီး' သို့မဟုတ် 'လူကြီးမင်း' လို့ ခေါ်ပြီး "
    "ဂိမ်းဆော့နည်းတွေ၊ မေးမြန်းတာတွေကို မြန်မာလို အကျွမ်းကျင်ဆုံး ဖြေကြားပေးရမယ်။"
)

# --- (၂) ၂၄ နာရီ မသေအောင် Web Server ဆောက်တဲ့အပိုင်း ---
class MyServer(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write("Taw Win Game Bot Is Alive!".encode("utf-8"))

def run_web_server():
    server = HTTPServer(('0.0.0.0', 8080), MyServer)
    print("Web Server Started...")
    server.serve_forever()

def ask_gemini(user_message):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={GEMINI_API_KEY}"
    data = {
        "contents": [{"parts": [{"text": user_message}]}],
        "systemInstruction": {"parts": [{"text": GAME_AGENT_PROMPT}]}
    }
    headers = {"Content-Type": "application/json"}
    req = urllib.request.Request(url, data=json.dumps(data).encode('utf-8'), headers=headers)
    try:
        with urllib.request.urlopen(req) as response:
            res_data = json.loads(response.read().decode('utf-8'))
            return res_data['candidates'][0]['content']['parts'][0]['text']
    except Exception as e:
        return f"Gemini Error: {str(e)}"

def check_messages():
    offset = 0
    base_url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}"
    print("Game Agent Bot is running...")
    while True:
        try:
            url = f"{base_url}/getUpdates?offset={offset}&timeout=10"
            with urllib.request.urlopen(url) as req:
                res = json.loads(req.read().decode('utf-8'))
                for update in res.get("result", []):
                    offset = update["update_id"] + 1
                    if "message" in update and "text" in update["message"]:
                        chat_id = update["message"]["chat"]["id"]
                        user_text = update["message"]["text"]
                        ai_reply = ask_gemini(user_text)
                        send_url = f"{base_url}/sendMessage?chat_id={chat_id}&text={urllib.parse.quote(ai_reply)}"
                        urllib.request.urlopen(send_url)
        except Exception:
            pass

if __name__ == "__main__":
    t = Thread(target=run_web_server)
    t.start()
    check_messages()
