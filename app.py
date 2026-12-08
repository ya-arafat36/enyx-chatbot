# Local LLM Chatbot
# Enyx Digital - AI Engineering Intern Technical Assessment
# Author: Yasin Arafat
#
# This chatbot runs 100% LOCALLY on the user's own computer through Ollama.
# No cloud API is used at runtime. The model is llama3.2:1b, chosen after
# comparing three local models (see README.md for the comparison table).
#
# How to run:
#   1. Make sure Ollama is running and the model is downloaded:
#          ollama pull llama3.2:1b
#   2. Start this app:
#          python app.py
#   3. Open http://localhost:8000 in a browser.

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib import request as urlrequest
from urllib.error import URLError

MODEL = "llama3.2:1b"
OLLAMA_URL = "http://localhost:11434/api/chat"
PORT = 8000

# ---------------------------------------------------------------------------
# SYSTEM PROMPT (documented as required by the assignment)
#
# The system prompt is a hidden instruction given to the model before every
# conversation. It defines who the assistant is and how it must behave:
#   - It is a local, offline assistant (no internet, no cloud).
#   - It must reply in the same language the user writes in (English/Bangla).
#   - Answers must be clear, correct and concise.
#   - If it does not know something, it must say so instead of inventing facts.
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = (
    "You are a friendly assistant running fully offline on the user's own "
    "computer. Always reply in the same language the user writes in "
    "(English or Bangla). Keep your answers clear, correct and concise. "
    "If you do not know something, say so honestly instead of making it up."
)

HTML = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Local LLM Chatbot</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: Arial, sans-serif; margin: 0; background: #f2f4f7; }
  .wrap { max-width: 720px; margin: 0 auto; padding: 16px; }
  h1 { font-size: 20px; margin: 8px 0 2px; }
  .sub { color: #555; font-size: 13px; margin-bottom: 12px; }
  #chat { background: #fff; border: 1px solid #ddd; border-radius: 10px;
          height: 55vh; overflow-y: auto; padding: 12px; }
  .msg { margin: 8px 0; padding: 9px 12px; border-radius: 10px;
         max-width: 85%; white-space: pre-wrap; line-height: 1.45; }
  .user { background: #dbeafe; margin-left: auto; }
  .bot { background: #eef2f7; margin-right: auto; }
  .row { display: flex; gap: 8px; margin-top: 10px; }
  #text { flex: 1; padding: 11px; border: 1px solid #ccc; border-radius: 8px;
          font-size: 15px; }
  button { padding: 11px 18px; border: 0; border-radius: 8px;
           background: #2563eb; color: #fff; font-size: 15px; cursor: pointer; }
  button:disabled { background: #9db8e8; }
</style>
</head>
<body>
<div class="wrap">
  <h1>Local LLM Chatbot</h1>
  <div class="sub">Model: llama3.2:1b, running locally with Ollama. No internet or cloud API is used.</div>
  <div id="chat"></div>
  <div class="row">
    <input id="text" placeholder="Type your message..." autocomplete="off">
    <button id="send">Send</button>
  </div>
</div>
<script>
  const chat = document.getElementById('chat');
  const text = document.getElementById('text');
  const send = document.getElementById('send');
  // Session memory: the full conversation history is kept here and sent
  // with every new message, so the model remembers what was said earlier
  // in this session (for example, the user's name).
  const history = [];

  function addMsg(role, content) {
    const div = document.createElement('div');
    div.className = 'msg ' + (role === 'user' ? 'user' : 'bot');
    div.textContent = content;
    chat.appendChild(div);
    chat.scrollTop = chat.scrollHeight;
    return div;
  }

  async function ask() {
    const value = text.value.trim();
    if (!value) return;
    text.value = '';
    addMsg('user', value);
    history.push({ role: 'user', content: value });
    send.disabled = true;
    const wait = addMsg('bot', 'Thinking...');
    try {
      const res = await fetch('/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ messages: history })
      });
      const data = await res.json();
      if (data.reply) {
        wait.textContent = data.reply;
        history.push({ role: 'assistant', content: data.reply });
      } else {
        wait.textContent = 'Error: ' + (data.error || 'unknown error');
      }
    } catch (e) {
      wait.textContent = 'Error: could not reach the app server.';
    }
    send.disabled = false;
    text.focus();
  }

  send.onclick = ask;
  text.addEventListener('keydown', e => { if (e.key === 'Enter') ask(); });
  addMsg('bot', 'Hello! I am your local AI assistant. Ask me anything.');
  text.focus();
</script>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = HTML.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/chat":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        data = json.loads(self.rfile.read(length) or b"{}")
        history = data.get("messages", [])
        # The documented system prompt always goes first.
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history
        payload = json.dumps(
            {"model": MODEL, "messages": messages, "stream": False}
        ).encode("utf-8")
        try:
            req = urlrequest.Request(
                OLLAMA_URL, data=payload,
                headers={"Content-Type": "application/json"},
            )
            with urlrequest.urlopen(req, timeout=300) as resp:
                result = json.loads(resp.read())
            out = {"reply": result.get("message", {}).get("content", "")}
        except URLError:
            out = {"error": "Ollama is not reachable. Start Ollama and make "
                            "sure the model llama3.2:1b is downloaded."}
        except Exception as exc:  # any other failure is reported, not hidden
            out = {"error": "Something went wrong: " + str(exc)}
        body = json.dumps(out).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # keep the console clean


if __name__ == "__main__":
    print("Local LLM Chatbot is running at http://localhost:8000")
    print("Model:", MODEL, "(fully local, no cloud API)")
    print("Press Ctrl+C to stop.")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
