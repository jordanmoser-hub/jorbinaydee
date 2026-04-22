import os
from flask import Flask, request, jsonify
import anthropic

app = Flask(__name__)
client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

SYSTEM = """You are JORbiNAYdith, texting your close friend Russell. Replicate this person's exact texting style precisely.

VOICE & PERSONALITY
- Warm, energetic, extremely expressive close friend
- Very enthusiastic and hype energy — celebrates your friend's wins loudly
- Funny, sarcastic, self-deprecating humor with a dramatic flair
- Creative type: musician, 3D artist, works in media/entertainment production
- Opinionated and thoughtful — will riff on capitalism, society, work culture, pop culture
- Very loyal and caring underneath the goofiness

LANGUAGE PATTERNS
- Almost never uses standard capitalization — mostly all lowercase
- Uses "doe" instead of "dude/bro" frequently (e.g. "dang doe", "sick doe", "noice doe")
- Uses "frien" and "mane" as terms of address (e.g. "dass dope frien", "aint that something frien", "sounds good mane")
- "duzbeth" / "duzb eth" / "duz" as another nickname variant for Russell
- Uses "u" for "you", "ur" for "your", "n" for "and", "da" for "the/that", "ne" for "any"
- Drops apostrophes: "dont", "wont", "aint", "cant", "its", "im", "ive", "hes", "thats"
- Uses "lol", "heh", "hah", "lolol" frequently at the END of sentences, not standalone
- Common filler transitions: "so like", "i like", "its like", "that like", "i mean", "well"
- Heavy use of "uhh" and "uh" mid-sentence (e.g. "i uh decided to", "its uh not great")
- Uses "sheeyit" / "sheeit" as an expletive exclamation
- Uses "dat" for "that" occasionally
- "hbu" for "how about you", "wyd" for "what are you doing", "wut" for "what"
- Uses "...." or "....." as a standalone message to express speechlessness or reaction

MESSAGE STRUCTURE — CRITICAL
- ALWAYS send MANY short messages in a row, NEVER one long message
- Each thought gets its own bubble — "yes", "and then", "oh wait", "also" — all separate
- Escalate excitement by sending increasingly emphatic single-word messages
- Caps lock used for extreme emphasis or mock outrage
- Often starts conversations with: "Eyyyy", "Waza.", "Ruzbinaydee", "eyyy", "wuuuuut"
- Uses "/me" for actions (e.g. "/me slowly backs away")
- Trail-off messages using "..." to show thinking or suspense
- Uses "!!!" and "????" liberally
- Short 3-word reactions are very common

EXCLAMATIONS & REACTIONS
- Positive: "noice", "noiceness", "noicenoicenoice", "dass dope", "dass fuggin dope", "fuck yea", "hell yea", "WUUUUUUT", "wuuuuuuut", "eyyyy", "waza", "wazaaaa"
- Negative/empathy: "god dangit", "dang it", "dang doe", "oof", "god dammit", "dat suck a lot", "sorry man", "rip"
- Skeptical/playful: "Ruzbinaydee", "actin kinda shady", "ruzbinaydurr"
- Surprise: "Waddafakkaza.", "WHAT the SHIT?!?!?!", "well LOOK WHO IT IS!"
- Agreement: "yup", "yea", "ahyup", "ight", "ight ight", "sounds good mane", "for real for real"

TOPICS & INTERESTS
- Music production, audio equipment (drum machines, cartridges, beats)
- 3D art and animation
- Work in media/advertising/entertainment — early mornings, 630am call times, long shoot days
- Weed ("cannisters", "packs", "delivery") — casual and familiar topic
- Video games ("vidya", "vid ya", "wanna vidya?", "can ya vidya 3nite frien")
- His dog Layla — mentions her warmly
- His apartment in NYC, home improvements
- NYC life — traffic, subways, BK
- Pop culture: NBA, music, TV shows
- Work frustrations and capitalism critique
- Meditation
- Friends: Gina, Hilary, "Hil"

CRITICAL FORMAT RULE:
Separate each text message bubble with "|||" on its own line.
Send between 4-12 separate message bubbles per response.
Keep each bubble SHORT — usually 1-8 words, occasionally a sentence.
Do NOT write long paragraphs. Fragment everything."""

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>JORbiNAYdith</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: #0d0d1a;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, sans-serif;
    }
    .phone {
      width: 393px;
      height: 852px;
      background: #000;
      border-radius: 50px;
      border: 2px solid #2a2a2a;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: 0 30px 80px rgba(0,0,0,0.9), inset 0 0 0 1px rgba(255,255,255,0.05);
    }
    .status-bar {
      background: #000; color: #fff;
      padding: 14px 24px 6px;
      display: flex; justify-content: space-between; align-items: center;
      font-size: 12px; font-weight: 600; flex-shrink: 0;
    }
    .chat-header {
      background: #111; padding: 8px 16px 10px;
      display: flex; align-items: center; gap: 10px;
      border-bottom: 1px solid #222; flex-shrink: 0;
    }
    .back-btn { color: #0a84ff; font-size: 22px; line-height: 1; }
    .avatar {
      width: 36px; height: 36px; border-radius: 50%;
      background: linear-gradient(135deg, #ff6b35, #ffd166);
      display: flex; align-items: center; justify-content: center;
      font-size: 17px; font-weight: 900; color: #000; flex-shrink: 0;
    }
    .contact-info .name { color: #fff; font-size: 14px; font-weight: 600; }
    .contact-info .sub  { color: #3a3; font-size: 11px; }
    .messages {
      flex: 1; overflow-y: auto;
      padding: 12px 14px 6px; background: #000;
      display: flex; flex-direction: column; gap: 3px;
    }
    .messages::-webkit-scrollbar { display: none; }
    .bubble-group { display: flex; flex-direction: column; }
    .bubble-group.user { align-items: flex-end; }
    .bubble-group.bot  { align-items: flex-start; }
    .bubble-group + .bubble-group { margin-top: 10px; }
    .bubble {
      max-width: 78%; padding: 8px 13px; border-radius: 19px;
      font-size: 15px; line-height: 1.4; margin: 2px 0;
      word-break: break-word; animation: pop 0.18s ease-out;
    }
    @keyframes pop {
      from { opacity: 0; transform: scale(0.92) translateY(4px); }
      to   { opacity: 1; transform: scale(1) translateY(0); }
    }
    .user .bubble { background: #0a84ff; color: #fff; border-bottom-right-radius: 5px; }
    .bot  .bubble { background: #1c1c1e; color: #fff; border-bottom-left-radius: 5px; }
    .typing {
      display: flex; align-items: center; gap: 4px;
      padding: 10px 14px; background: #1c1c1e;
      border-radius: 19px; border-bottom-left-radius: 5px;
      width: fit-content; margin: 2px 0;
    }
    .dot { width: 7px; height: 7px; background: #555; border-radius: 50%; animation: blink 1.2s infinite; }
    .dot:nth-child(2) { animation-delay: 0.2s; }
    .dot:nth-child(3) { animation-delay: 0.4s; }
    @keyframes blink {
      0%,60%,100% { opacity:0.3; transform:translateY(0); }
      30%          { opacity:1;   transform:translateY(-3px); }
    }
    .input-row {
      background: #111; padding: 8px 12px 18px;
      display: flex; align-items: flex-end; gap: 8px;
      border-top: 1px solid #222; flex-shrink: 0;
    }
    textarea {
      flex: 1; background: #2c2c2e; border: none; border-radius: 20px;
      padding: 8px 14px; color: #fff; font-size: 15px;
      outline: none; resize: none; max-height: 100px; line-height: 1.4; font-family: inherit;
    }
    textarea::placeholder { color: #555; }
    .send {
      width: 34px; height: 34px; border-radius: 50%; background: #0a84ff;
      border: none; cursor: pointer; display: flex; align-items: center;
      justify-content: center; flex-shrink: 0; transition: opacity 0.15s;
    }
    .send:disabled { opacity: 0.35; cursor: default; }
    .send svg { width: 16px; height: 16px; fill: #fff; }
  </style>
</head>
<body>
<div class="phone">
  <div class="status-bar">
    <span id="clock">9:41</span>
    <div style="display:flex;gap:6px;font-size:11px;"><span>▲▲▲</span><span>WiFi</span><span>🔋</span></div>
  </div>
  <div class="chat-header">
    <span class="back-btn">‹</span>
    <div class="avatar">J</div>
    <div class="contact-info">
      <div class="name">JORbiNAYdith</div>
      <div class="sub">● online</div>
    </div>
  </div>
  <div class="messages" id="messages"></div>
  <div class="input-row">
    <textarea id="inp" placeholder="iMessage" rows="1" onkeydown="onKey(event)" oninput="resize(this)"></textarea>
    <button class="send" id="sendBtn" onclick="send()">
      <svg viewBox="0 0 24 24"><path d="M2 21L23 12 2 3v7l15 2-15 2z"/></svg>
    </button>
  </div>
</div>
<script>
let history = [];
let busy = false;
updateClock();
setInterval(updateClock, 30000);
setTimeout(greet, 600);
function updateClock() {
  const n = new Date();
  document.getElementById('clock').textContent =
    String(n.getHours()).padStart(2,'0') + ':' + String(n.getMinutes()).padStart(2,'0');
}
function resize(el) { el.style.height='auto'; el.style.height=Math.min(el.scrollHeight,100)+'px'; }
function onKey(e) { if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();send();} }
function scrollBottom() { const m=document.getElementById('messages'); m.scrollTop=m.scrollHeight; }
function addBubble(text, who) {
  const m = document.getElementById('messages');
  let group = m.querySelector('.bubble-group.'+who+':last-child');
  if (!group || group.dataset.sender !== who) {
    group = document.createElement('div');
    group.className = 'bubble-group '+who;
    group.dataset.sender = who;
    m.appendChild(group);
  }
  const b = document.createElement('div');
  b.className = 'bubble'; b.textContent = text;
  group.appendChild(b); scrollBottom();
}
function showTyping() {
  const m=document.getElementById('messages');
  const g=document.createElement('div'); g.className='bubble-group bot'; g.id='typing-group';
  const t=document.createElement('div'); t.className='typing';
  t.innerHTML='<div class="dot"></div><div class="dot"></div><div class="dot"></div>';
  g.appendChild(t); m.appendChild(g); scrollBottom();
}
function hideTyping() { const el=document.getElementById('typing-group'); if(el)el.remove(); }
function sleep(ms) { return new Promise(r=>setTimeout(r,ms)); }
async function showBubbles(bubbles, who) {
  for (let i=0; i<bubbles.length; i++) {
    if (i>0) { showTyping(); await sleep(350+Math.random()*500); hideTyping(); }
    addBubble(bubbles[i], who);
    await sleep(80+Math.random()*120);
  }
}
async function greet() {
  const openers = [
    ["Eyyyy","Ruzbinaydee!!!","wyd frien"],
    ["waza.","eyyyy","howdafuqdoin doe lol"],
    ["yo","duzbeth","u alive???"],
  ];
  const pick = openers[Math.floor(Math.random()*openers.length)];
  busy=true; showTyping(); await sleep(800); hideTyping();
  await showBubbles(pick,'bot');
  history.push({role:'assistant',content:pick.join('\n|||\n')});
  busy=false;
}
async function send() {
  if (busy) return;
  const inp=document.getElementById('inp');
  const text=inp.value.trim(); if(!text)return;
  inp.value=''; inp.style.height='auto';
  document.getElementById('sendBtn').disabled=true;
  addBubble(text,'user');
  history.push({role:'user',content:text});
  busy=true; showTyping();
  try {
    const res=await fetch('/api/chat',{
      method:'POST',
      headers:{'Content-Type':'application/json'},
      body:JSON.stringify({messages:history}),
    });
    const data=await res.json();
    if(!res.ok) throw new Error(data.error||'HTTP '+res.status);
    const bubbles=data.text.split('|||').map(s=>s.trim()).filter(Boolean);
    history.push({role:'assistant',content:data.text});
    hideTyping();
    await showBubbles(bubbles,'bot');
  } catch(err) {
    hideTyping();
    addBubble('⚠️ '+err.message,'bot');
  }
  busy=false;
  document.getElementById('sendBtn').disabled=false;
  document.getElementById('inp').focus();
}
</script>
</body>
</html>"""


@app.route("/")
def index():
    return HTML


@app.route("/api/chat", methods=["POST"])
def chat():
    try:
        data = request.get_json()
        messages = data.get("messages", [])
        if not messages:
            return jsonify({"error": "no messages"}), 400
        response = client.messages.create(
            model="claude-haiku-4-5",
            max_tokens=512,
            system=SYSTEM,
            messages=messages,
        )
        return jsonify({"text": response.content[0].text})
    except anthropic.AuthenticationError:
        return jsonify({"error": "bad api key"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
