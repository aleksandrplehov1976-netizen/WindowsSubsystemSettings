"""Озвучивает слова, примеры и реплики уроков в папку audio/.
Запуск: pip install edge-tts, затем python make_audio.py рядом с JSON-файлами."""
import asyncio, glob, hashlib, json, os
import edge_tts

VOICE = "fr-FR-VivienneMultilingualNeural"   # другой вариант: fr-FR-DeniseNeural
RATE = "-8%"                                 # чуть медленнее обычного
USER_NAME = ""                               # то же имя, что в приложении

texts = set()

def word(w):
    if isinstance(w, dict):
        if w.get("fr"): texts.add(w["fr"])
        for ex in w.get("ex", []): texts.add(ex[0])

for w in json.load(open("vocab.json", encoding="utf-8"))["words"].values():
    word(w)

for path in glob.glob("*lessonsdata.json"):
    for lesson in json.load(open(path, encoding="utf-8"))["lessons"]:
        for w in lesson.get("words", []): word(w)
        chat = lesson.get("chat") or {}
        fb = chat.get("fallback") or chat
        for t in (chat.get("opening"), fb.get("bot"), fb.get("reply"), fb.get("sample")):
            if t and ("{name}" not in t or USER_NAME):
                texts.add(t.replace("{name}", USER_NAME))

async def main():
    os.makedirs("audio", exist_ok=True)
    index = {}
    for t in sorted(x.strip() for x in texts if x.strip()):
        name = hashlib.sha1(f"{VOICE}{RATE}{t}".encode()).hexdigest()[:16] + ".mp3"
        path = os.path.join("audio", name)
        if not os.path.exists(path):
            try:
                await edge_tts.Communicate(t, VOICE, rate=RATE).save(path + ".tmp")
                os.replace(path + ".tmp", path)
            except Exception as e:
                print("не получилось:", t, e)
                continue
        index[t] = name
        print(len(index), t)
    with open("audio/index.json", "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    print("готово:", len(index), "из", len(texts))

asyncio.run(main())
