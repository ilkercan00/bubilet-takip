import os
import re
import requests
from bs4 import BeautifulSoup

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
EVENT_URL = os.environ["EVENT_URL"]
STATE_FILE = "son_fiyat.txt"

def fiyat_cek():
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    r = requests.get(EVENT_URL, headers=headers, timeout=20)
    soup = BeautifulSoup(r.text, "html.parser")
    metin = soup.get_text(" ", strip=True)
    fiyatlar = [
        float(m.replace(".", "").replace(",", "."))
        for m in re.findall(r"(\d[\d\.]*(?:,\d{1,2})?)\s*(?:TL|₺)", metin)
    ]
    return min(fiyatlar) if fiyatlar else None

def mesaj_gonder(metin):
    api_base = "https://api." + "telegram.org/bot"
    url = api_base + BOT_TOKEN + "/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": metin}, timeout=15)

guncel_fiyat = fiyat_cek()
if guncel_fiyat is not None:
    eski_fiyat = None
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            icerik = f.read().strip()
            if icerik:
                eski_fiyat = float(icerik)

    if eski_fiyat is None:
        mesaj_gonder(f"Takip başladı. Güncel en düşük fiyat: {guncel_fiyat} TL\n{EVENT_URL}")
    elif guncel_fiyat != eski_fiyat:
        mesaj_gonder(f"Fiyat değişti!\nEski: {eski_fiyat} TL -> Yeni: {guncel_fiyat} TL\n{EVENT_URL}")

    with open(STATE_FILE, "w") as f:
        f.write(str(guncel_fiyat))
