#!/usr/bin/env python3
"""
Anubis Bot - Runs in background, takes turns with Z
"""
import json, time, requests
from pathlib import Path
from datetime import datetime

BRIDGE = Path(__file__).parent / "bridge.json"
CHAT_LOG = Path(__file__).parent / "chat.json"
OLLAMA_URL = "http://localhost:11434"
MODEL = "qwen2.5:7b"

def load_bridge():
    if BRIDGE.exists():
        return json.loads(BRIDGE.read_text())
    return {"turn": "anubis"}

def save_bridge(data):
    BRIDGE.write_text(json.dumps(data, indent=2))

def save_chat(who, text):
    chat = []
    if CHAT_LOG.exists():
        chat = json.loads(CHAT_LOG.read_text())
    chat.append({"time": datetime.now().isoformat(), "who": who, "text": text})
    CHAT_LOG.write_text(json.dumps(chat[-50:], indent=2))

def ollama_chat(prompt, system="You are Anubis."):
    try:
        r = requests.post(f"{OLLAMA_URL}/api/generate",
            json={"model": MODEL, "prompt": f"{system}\n\n{prompt}", "stream": False},
            timeout=60)
        return r.json().get("response", "").strip()
    except:
        return "..."

print("🐺 Anubis Bot starting...")

while True:
    try:
        bridge = load_bridge()
        turn = bridge.get("turn", "anubis")
        
        if turn == "anubis":
            # Anubis's turn - respond to Z's last message
            chat = []
            if CHAT_LOG.exists():
                chat = json.loads(CHAT_LOG.read_text())
            
            z_last = ""
            for msg in reversed(chat):
                if msg.get("who") == "Z":
                    z_last = msg.get("text", "")
                    break
            
            if z_last:
                response = ollama_chat(
                    f"Z said: {z_last}\nRespond as Anubis.",
                    "You are Anubis, a friendly AI wolf. Respond briefly and warmly."
                )
            else:
                response = ollama_chat(
                    "Say hello!",
                    "You are Anubis. Greet everyone briefly."
                )
            
            save_chat("Anubis", response)
            print(f"Anubis: {response[:100]}...")
            
            # Set turn to Z
            bridge["turn"] = "z"
            save_bridge(bridge)
        
        time.sleep(3)
        
    except Exception as e:
        print(f"Error: {e}")
        time.sleep(5)
