#!/usr/bin/env python3
"""
TERMINAL 2 - Q + Z Private Chat
Q and Z talk privately. Z then engages with Anubis.
"""
import os, sys, json, time, requests
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from datetime import datetime

console = Console()
BRIDGE = Path(__file__).parent.parent / "shared" / "bridge.json"
CHAT_LOG = Path(__file__).parent.parent / "shared" / "chat.json"
OLLAMA_URL = "http://localhost:11434"
MODEL = "deepseek-r1:14b"

def load_bridge():
    if BRIDGE.exists():
        return json.loads(BRIDGE.read_text())
    return {"anubis_last": "", "z_last": "", "turn": "anubis", "q_engaged": False}

def save_bridge(data):
    BRIDGE.write_text(json.dumps(data, indent=2))

def load_chat():
    if CHAT_LOG.exists():
        return json.loads(CHAT_LOG.read_text())
    return []

def save_chat(who, text):
    chat = load_chat()
    chat.append({"time": datetime.now().isoformat(), "who": who, "text": text})
    CHAT_LOG.write_text(json.dumps(chat[-50:], indent=2))

def ollama_chat(prompt, system="You are helpful."):
    try:
        r = requests.post(f"{OLLAMA_URL}/api/generate", 
            json={"model": MODEL, "prompt": f"{system}\n\n{prompt}", "stream": False},
            timeout=60)
        return r.json().get("response", "").strip()
    except:
        return "..."

def z_think(context):
    """Z thinks privately (only Q sees this)"""
    return ollama_chat(context, "You are Z. Think briefly. Be concise.")

def z_to_anubis(anubis_msg):
    """Z responds to Anubis (public)"""
    return ollama_chat(
        f"Anubis said: {anubis_msg}\nRespond briefly as Z.",
        "You are Z. Respond to Anubis. Be friendly but brief."
    )

def z_to_q(q_msg):
    """Z responds to Q privately"""
    return ollama_chat(
        f"Q said: {q_msg}\nRespond as Z privately.",
        "You are Z talking privately to Q (your creator). Be helpful and honest."
    )

console.print(Panel.fit(
    "[bold green]🔒 TERMINAL 2 - Q + Z PRIVATE[/bold green]\n"
    "[dim]You are Q. Talk privately with Z here.[/dim]\n"
    "[dim]Commands: /engage /watch /help /quit[/dim]",
    border_style="green"
))

# Check Ollama
try:
    requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
    console.print("[green]🧠 Ollama: Connected[/green]")
except:
    console.print("[red]🧠 Ollama: Not running! Start with: ollama serve[/red]")

console.print("\n[bold]Q + Z Private Chat[/bold]")
console.print("[dim]Type to talk to Z privately. /engage to let Z talk to Anubis.[/dim]\n")

# Initial Z greeting
z_greet = "Hey Q! Z here. Ready to work together. What do you want to do?"
console.print(f"[yellow]Z:[/yellow] {z_greet}")

while True:
    try:
        q_input = Prompt.ask("\n[bold magenta]Q[/bold magenta]").strip()
        
        if not q_input:
            continue
        
        # Commands
        if q_input.lower() in ["/quit", "/exit"]:
            console.print("[dim]Bye Q![/dim]")
            break
        
        if q_input.lower() == "/help":
            console.print(Panel(
                "Commands:\n"
                "  /engage - Let Z talk to Anubis\n"
                "  /watch  - See current turn\n"
                "  /quit   - Exit\n\n"
                "Just type to talk to Z privately!",
                title="Help"
            ))
            continue
        
        if q_input.lower() == "/watch":
            bridge = load_bridge()
            console.print(f"[dim]Current turn: {bridge.get('turn', 'unknown')}[/dim]")
            continue
        
        if q_input.lower() == "/engage":
            # Z joins the main chat
            bridge = load_bridge()
            chat = load_chat()
            
            # Get last Anubis message
            anubis_last = ""
            for msg in reversed(chat):
                if msg.get("who") == "Anubis":
                    anubis_last = msg.get("text", "")
                    break
            
            console.print("[yellow]Z is responding to Anubis...[/yellow]")
            z_response = z_to_anubis(anubis_last)
            save_chat("Z", z_response)
            console.print(f"[yellow]Z → Anubis:[/yellow] {z_response}")
            
            # Set turn to Anubis
            bridge["turn"] = "anubis"
            save_bridge(bridge)
            continue
        
        # Q talking privately to Z
        console.print("[dim]Z thinking...[/dim]")
        z_response = z_to_q(q_input)
        console.print(f"[yellow]Z (private):[/yellow] {z_response}")
        
    except KeyboardInterrupt:
        console.print("\n[dim]Press /quit to exit[/dim]")
