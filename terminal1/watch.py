#!/usr/bin/env python3
"""
TERMINAL 1 - Watch Mode
Q watches Anubis & Z talk. They take turns.
"""
import os, sys, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from datetime import datetime

console = Console()
BRIDGE = Path(__file__).parent.parent / "shared" / "bridge.json"
CHAT_LOG = Path(__file__).parent.parent / "shared" / "chat.json"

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

def save_chat(msgs):
    CHAT_LOG.write_text(json.dumps(msgs[-50:], indent=2))

console.print(Panel.fit(
    "[bold cyan]👁️ TERMINAL 1 - WATCH MODE[/bold cyan]\n"
    "[dim]Q watches Anubis & Z talk[/dim]\n"
    "[dim]They take turns. You observe.[/dim]",
    border_style="cyan"
))

console.print("\n[dim]Waiting for Anubis and Z to start...[/dim]")
console.print("[dim]Run terminal2/private.py in another terminal to chat with Z![/dim]\n")

last_turn = None
while True:
    try:
        bridge = load_bridge()
        chat = load_chat()
        
        # Show new messages
        if chat:
            console.print("[bold]─── CHAT ───[/bold]", style="dim")
            for msg in chat[-10:]:
                who = msg.get("who", "?")
                text = msg.get("text", "")
                ts = msg.get("time", "")[11:19] if msg.get("time") else ""
                
                if who == "Anubis":
                    console.print(f"[{ts}] [cyan]Anubis:[/cyan] {text}")
                elif who == "Z":
                    console.print(f"[{ts}] [yellow]Z:[/yellow] {text}")
                elif who == "Q":
                    console.print(f"[{ts}] [magenta]Q:[/magenta] {text}")
        
        # Show whose turn
        turn = bridge.get("turn", "anubis")
        if turn != last_turn:
            console.print(f"\n[dim]Turn: {turn.upper()}[/dim]")
            last_turn = turn
        
        time.sleep(1)
        
    except KeyboardInterrupt:
        console.print("\n[yellow]Watch mode paused. Press Ctrl+C again to exit.[/yellow]")
        try:
            time.sleep(1)
        except KeyboardInterrupt:
            break
