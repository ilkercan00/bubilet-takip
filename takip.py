import os
import re
import requests
from camoufox.sync_api import Camoufox

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
EVENT_URL = os.environ["EVENT_URL"]
STATE_FILE = "son_fiyat.txt"

def mesaj_gonder(metin):
    api_base = "https://api." + "telegram.org/bot"
    url = api_base + BOT_TOKEN + "/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": metin}, timeout=15)

with Camoufox(headless=True) as browser:
    page = browser.new_page()
    page.goto(EVENT_URL, wait_until="domcontentloaded", timeout=40000)
    page.wait_for_timeout(10000)
    metin = page.inner_text("body")

fiyatlar = re.findall(r"\d[\d\.]*(?:,\d{1,2})?\s*(?:₺|TL)", metin)
if fiyatlar:
    satirlar = [s.strip() for s in metin.splitlines() if s.strip()]
    sonuclar = []
    for i, satir in enumerate(satirlar):
        if re.fullmatch(r"\d[\d\.]*(?:,\d{1,2})?\s*(?:₺|TL)", satir):
            kategori = satirlar[i - 1] if i > 0 else "Bilet"
            sonuclar.append(f"• {kategori}: {satir}")
    guncel_durum = "\n".join(sonuclar) if sonuclar else "\n".join(dict.fromkeys(fiyatlar))

    eski_durum = None
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            eski_durum = f.read().strip()

    if not eski_durum:
        mesaj_gonder(f"✅ Takip başladı! Güncel kategoriler:\n\n{guncel_durum}\n\n{EVENT_URL}")
    elif guncel_durum != eski_durum:
        mesaj_gonder(f"🚨 Bilet fiyatlarında değişiklik var!\n\nYeni Durum:\n{guncel_durum}\n\n{EVENT_URL}")

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        f.write(guncel_durum)
else:
    print("Engel asilamadi:", metin[:200])
