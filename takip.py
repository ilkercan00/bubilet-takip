import os
import re
import requests
from playwright.sync_api import sync_playwright

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]
EVENT_URL = os.environ["EVENT_URL"]
STATE_FILE = "son_fiyat.txt"

def kategori_fiyatlarini_cek():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=["--disable-blink-features=AutomationControlled"]
        )
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            viewport={"width": 1366, "height": 768},
            locale="tr-TR"
        )
        page = context.new_page()
        page.goto(EVENT_URL, wait_until="domcontentloaded", timeout=35000)
        page.wait_for_timeout(6000)
        metin = page.inner_text("body")
        browser.close()

    satirlar = [s.strip() for s in metin.splitlines() if s.strip()]
    sonuclar = []
    for i, satir in enumerate(satirlar):
        if re.fullmatch(r"\d[\d\.]*(?:,\d{1,2})?\s*(?:₺|TL)", satir):
            kategori = satirlar[i - 1] if i > 0 else "Bilet"
            sonuclar.append(f"• {kategori}: {satir}")

    if not sonuclar:
        fiyatlar = re.findall(r"\d[\d\.]*(?:,\d{1,2})?\s*(?:₺|TL)", metin)
        sonuclar = [f"• Bilet: {f}" for f in dict.fromkeys(fiyatlar)]

    return "\n".join(sonuclar) if sonuclar else None

def mesaj_gonder(metin):
    api_base = "https://api." + "telegram.org/bot"
    url = api_base + BOT_TOKEN + "/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": metin}, timeout=15)

guncel_durum = kategori_fiyatlarini_cek()
if guncel_durum:
    eski_durum = None
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            eski_durum = f.read().strip()

    if not eski_durum:
        mesaj_gonder(f"✅ Takip başladı! Güncel kategoriler:\n\n{guncel_durum}\n\n{EVENT_URL}")
    elif guncel_durum != eski_durum:
        mesaj_gonder(f"🚨 Bilet fiyatlarında/kategorilerde değişiklik var!\n\nYeni Durum:\n{guncel_durum}\n\n{EVENT_URL}")

    with open(STATE_FILE, "w", encoding="utf-8") as f:
        f.write(guncel_durum)
else:
    print("Fiyat bilgisi okunamadi.")
