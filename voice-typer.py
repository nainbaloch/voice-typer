# voice-typer.py — F9 → bolo → F9 → text ZCode mein paste!
# Urdu bolo → Roman Urdu likhega | English bolo → English likhega
# Offline (faster-whisper) — Urdu→Roman auto-convert built-in

import sys, time, threading, re
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
from pynput import keyboard
import pyperclip
import winsound

MODEL_SIZE = "small"         # Urdu accuracy ke liye (base se better)
HOTKEY = keyboard.Key.f9
TARGET_LANG = None           # None = auto-detect (urdu/english)
ROMAN_OUTPUT = True          # True = Urdu script ko Roman Urdu mein convert karke paste

# ---------- Urdu → Roman Urdu ----------

URDU_WORDS = {
    "میں": "main", "ہے": "hai", "ہیں": "hain", "نہیں": "nahi", "کیا": "kya",
    "کیسے": "kaise", "کیسا": "kaisa", "کیسی": "kaisi", "تم": "tum", "آپ": "aap",
    "ہم": "hum", "یہ": "ye", "وہ": "wo", "کو": "ko", "کا": "ka", "کی": "ki",
    "کے": "ke", "سے": "se", "اور": "aur", "بھی": "bhi", "تو": "to",
    "ہمارا": "hamara", "تمہارا": "tumhara", "میرا": "mera", "میری": "meri",
    "کرنا": "karna", "کرو": "karo", "کر": "kar", "ہوا": "hua", "ہو": "ho",
    "ہوں": "hun", "اکاؤنٹ": "account", "بناؤ": "banao", "بنا": "bana",
    "چاہیے": "chahiye", "چاہتا": "chahta", "دو": "do", "دے": "de",
    "ویڈیو": "video", "ویڈیو": "video", "ایجنٹ": "agent", "کمپیوٹر": "computer",
    "ٹھیک": "theek", "بہت": "bohat", "زیادہ": "zyada", "اب": "ab",
    "پھر": "phir", "لیں": "lein", "لو": "lo", "گیا": "gaya", "گئی": "gayi",
    "یہاں": "yahan", "وہاں": "wahan", "کب": "kab", "کہاں": "kahan",
    "کیوں": "kyun", "کون": "kaun", "خوب": "khoob", "سلام": "salam",
    "شکریہ": "shukriya", "السلام": "assalam", "علیکم": "alaikum",
}

URDU_CHARS = [
    ("آ", "aa"), ("أ", "a"), ("ا", "a"), ("ب", "b"), ("پ", "p"), ("ت", "t"),
    ("ٹ", "t"), ("ث", "s"), ("ج", "j"), ("چ", "ch"), ("ح", "h"), ("خ", "kh"),
    ("د", "d"), ("ڈ", "d"), ("ذ", "z"), ("ر", "r"), ("ڑ", "r"), ("ز", "z"),
    ("ژ", "zh"), ("س", "s"), ("ش", "sh"), ("ص", "s"), ("ض", "z"), ("ط", "t"),
    ("ظ", "z"), ("ع", "a"), ("غ", "gh"), ("ف", "f"), ("ق", "q"), ("ک", "k"),
    ("گ", "g"), ("ل", "l"), ("م", "m"), ("ن", "n"), ("ں", "n"), ("و", "o"),
    ("ہ", "h"), ("ھ", "h"), ("ء", ""), ("ی", "i"), ("ے", "e"), ("ئ", "y"),
    ("۔", "."), ("،", ","), ("؟", "?"),
]

def has_urdu(s):
    return any("\u0600" <= ch <= "\u06FF" for ch in s)

def romanize(s):
    if not has_urdu(s):
        return s
    out = []
    for word in s.split():
        if word in URDU_WORDS:
            out.append(URDU_WORDS[word]); continue
        r = ""
        for ch in word:
            mapped = False
            for u, rom in URDU_CHARS:
                if ch == u: r += rom; mapped = True; break
            if not mapped and not ("\u0600" <= ch <= "\u06FF"):
                r += ch
        out.append(r)
    return " ".join(out)

# ---------- Voice engine ----------

print(f"🤖 Voice Typer — model '{MODEL_SIZE}' loading (pehli dafa ~460MB download)...")
model = WhisperModel(MODEL_SIZE, device="cpu", compute_type="int8")
print("✅ Model READY! ZCode ke chat box mein cursor rakho aur F9 dabao.")

recording = False
chunks = []
lock = threading.Lock()

def audio_callback(indata, frames, t, status_):
    if recording:
        with lock:
            chunks.append(indata.copy())

stream = sd.InputStream(samplerate=16000, channels=1, dtype="float32", callback=audio_callback)
stream.start()

def beep(freq, dur):
    try: winsound.Beep(freq, dur)
    except Exception: pass

def process(data):
    print("⏳ Converting...")
    try:
        segments, info = model.transcribe(data.flatten(), language=TARGET_LANG, vad_filter=True)
        text = " ".join(s.text.strip() for s in segments).strip()
    except Exception as e:
        print(f"❌ Error: {e}"); return
    if not text:
        print("😕 Kuch suna nahi ja saka — dobara try karo")
        return
    final = romanize(text) if ROMAN_OUTPUT else text
    print(f"📝 [{info.language}] {final}")
    pyperclip.copy(final)
    kb = keyboard.Controller()
    kb.press(keyboard.Key.ctrl); kb.press("v"); time.sleep(0.06)
    kb.release("v"); kb.release(keyboard.Key.ctrl)
    beep(1200, 200)
    print("✅ Paste ho gaya! (F9 dobara = naya message)")

def toggle():
    global recording
    if not recording:
        with lock: chunks.clear()
        recording = True
        beep(1000, 120)
        print("🔴 RECORDING — bolo! (dobara F9 = bhej do)")
    else:
        recording = False
        beep(600, 150)
        with lock: data = np.concatenate(chunks, axis=0) if chunks else None
        if data is None or len(data) < 3200:
            print("😕 Bahut chhoti recording — thoda lamba bolo")
            return
        threading.Thread(target=process, args=(data,), daemon=True).start()

def on_press(key):
    if key == HOTKEY:
        toggle()

print("🎧 F9 listening... (band = ye window close)")
with keyboard.Listener(on_press=on_press) as listener:
    listener.join()
