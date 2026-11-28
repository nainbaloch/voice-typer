# 🎤 Voice Typer — Bolo, ZCode/Chat Mein Type Ho Jayega

F9 global hotkey se voice dictation — **offline** speech-to-text (faster-whisper).
Urdu bolo → **Roman Urdu** type hota hai. English bolo → English.

## Setup

```bash
uv venv .venv
uv pip install --python .venv faster-whisper sounddevice pynput pyperclip
```

## Run

```bash
run-voice-typer.bat
# ya
.venv\Scripts\python.exe voice-typer.py
```

## Use

1. Kisi bhi text field mein cursor rakho (ZCode, chat, Notepad — kahin bhi)
2. **F9** dabao → beep → bolo
3. **F9** dobara → beep → text **auto-paste** ho jayega

## Settings (voice-typer.py mein)

| Setting | Default | Options |
|---------|---------|---------|
| `MODEL_SIZE` | `small` | `base` (fast) / `medium` (best Urdu) |
| `ROMAN_OUTPUT` | `True` | `False` = Urdu script output |
| `HOTKEY` | `F9` | Koi bhi pynput key |

## Files

| File | Kya |
|------|-----|
| `voice-typer.py` | Desktop voice typer (hotkey + whisper + auto-paste) |
| `voice-agent.html` | Browser-based version (Chrome Web Speech API, Urdu/English selector) |
| `run-voice-typer.bat` | One-click launcher |

## Notes

- Model pehli run pe download hota hai (~460MB small)
- Offline kaam karta hai download ke baad
- Urdu → Roman conversion: common words dict + character mapping
