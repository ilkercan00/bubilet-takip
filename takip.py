import os
import re
import requests
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
EVENT_URL = os.environ["EVENT_URL"]
STATE_FILE = "son_fiyat.txt"

def mesaj_gonder(metin):
    api_base = "https://api." + "telegram.org/bot"
    url = api_base + BOT_TOKEN + "/sendMessage"
    r = requests.post(url, json={"chat_id": CHAT_ID, "text": metin}, timeout=15)
    print("Telegram yaniti:", r.status_code, r.text)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        locale="tr-TR"
    )
    page = context.new_page()
    page.goto(EVENT_URL, wait_until="domcontentloaded", timeout=35000)
    page.wait_for_timeout(6000)
    baslik = page.title()
    metin = page.inner_text("body")
    browser.close()

print("SAYFA BASLIGI:", baslik)
print("SAYFA ICERIGI (ILK 600 KARAKTER):")
print(metin[:600])

fiyatlar = re.findall(r"\d[\d\.]*(?:,\d{1,2})?\s*(?:₺|TL)", metin)
print("BULUNAN FIYATLAR:", fiyatlar)

if fiyatlar:
    satirlar = [s.strip() for s in metin.splitlines() if s.strip()]
    sonuclar = []
    for i, satir in enumerate(satirlar):
        if re.fullmatch(r"\d[\d\.]*(?:,\d{1,2})?\s*(?:₺|TL)", satir):
            kategori = satirlar[i - 1] if i > 0 else "Bilet"
            sonuclar.append(f"• {kategori}: {satir}")
    guncel_durum = "\n".join(sonuclar) if sonuclar else "\n".join(dict.fromkeys(fiyatlar))
    mesaj_gonder(f"✅ Takip başladı!\n\n{guncel_durum}\n\n{EVENT_URL}")
