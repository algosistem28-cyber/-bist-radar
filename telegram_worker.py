from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import re
import threading
import time
import xml.etree.ElementTree as ET
import requests
from ayarlar import STRATEJILER, TR_SAAT

TELEGRAM_BOT_TOKEN = "6411229537:AAFgf2ok1PfwKEf8OIvN2JHhZheRFYZITtM"
TELEGRAM_CHAT_ID = "1469786909"
TV_SESSION_ID = "ixhkuu86ag3cifm1ifdlo8qbgbd5anvn"
TV_SESSION_SIGN = "v3:JEInMCJI0/C2tfiSK1Hx0DHDGU5nsv91sKcwD7tZgjU="

PUSU_DUSUS_ORANI = 1.5
KAR_AL_ORANI = 3.0
MAX_GUNLUK_TUR = 2

TV_SCAN_URL = "".join(["https://", "scanner.", "tradingview.", "com/turkey/scan"])
TG_API_URL = "".join(["https://", "api.", "telegram.", "org/bot", TELEGRAM_BOT_TOKEN, "/sendMessage"])
BRUT_RSS_URL = "".join(["https://", "news.", "google.", "com/rss/search?q=brut+takas+tedbir+KAP+BIST&hl=tr&gl=TR&ceid=TR:tr"])
TV_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Origin": "https://tradingview.com",
    "Referer": "https://tradingview.com",
}

def telegram_mesaj_gonder(metin):
    try:
        r = requests.post(
            TG_API_URL,
            json={"chat_id": TELEGRAM_CHAT_ID, "text": metin, "parse_mode": "HTML"},
            timeout=10,
        )
        return r.status_code == 200, r.text
    except Exception as e:
        return False, str(e)

def brut_takas_listesi_getir():
    brut_set = set()
    try:
        r = requests.get(BRUT_RSS_URL, headers=TV_HEADERS, timeout=8)
        if r.status_code == 200:
            root = ET.fromstring(r.content)
            for item in root.findall(".//item")[:20]:
                t_el = item.find("title")
                if t_el is not None and t_el.text:
                    metin = t_el.text.upper()
                    if "BRÜT TAKAS" in metin or "BRUT TAKAS" in metin:
                        for k in re.findall(r"\b[A-Z]{4,5}\b", metin):
                            if k not in {"BIST", "KAP", "SPK", "BRUT", "TAKAS", "PAY", "EMIR", "TEDBIR", "HABER", "BORSA"}:
                                brut_set.add(k)
    except Exception:
        pass
    return brut_set

def tarama_ve_alarm_dongusu():
    cookies = {}
    if TV_SESSION_ID:
        cookies["sessionid"] = TV_SESSION_ID
    if TV_SESSION_SIGN:
        cookies["sessionid_sign"] = TV_SESSION_SIGN

    aktif_gun = ""
    pusu_kayitlari = {}
    gunluk_tur_sayaci = {}
    son_fiyatlar = {}
    gonderilen_devre = set()
    brut_set = set()
    son_brut_guncelleme = 0

    time.sleep(3)
    telegram_mesaj_gonder(
        "🤖 <b>BIST 7/24 Telegram Alarm Robotu Güncellendi!</b>\n"
        "Yeni 3 stratejiniz (1. Balina Takibi, 2. CMF Taraması, 3. CMF MFI) aktif."
    )

    while True:
        try:
            simdi = datetime.now(TR_SAAT)
            bugun_str = simdi.strftime("%Y-%m-%d")
            if bugun_str != aktif_gun:
                aktif_gun = bugun_str
                pusu_kayitlari.clear()
                gunluk_tur_sayaci.clear()
                son_fiyatlar.clear()
                gonderilen_devre.clear()

            if time.time() - son_brut_guncelleme > 1800:
                brut_set = brut_takas_listesi_getir()
                son_brut_guncelleme = time.time()

            if simdi.weekday() < 5 and (9, 55) <= (simdi.hour, simdi.minute) <= (18, 15):
                guncel_harita = {}
                for strateji_adi, filtreler in STRATEJILER.items():
                    sorgu = {
                        "filter": filtreler,
                        "options": {"lang": "tr"},
                        "markets": ["turkey"],
                        "symbols": {"query": {"types": []}, "tickers": []},
                        "columns": ["name", "close", "change", "relative_volume_10d_calc"],
                        "sort": {"sortBy": "relative_volume_10d_calc", "sortOrder": "desc"},
                        "range": [0, 60],
                    }
                    r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, cookies=cookies, timeout=12)
                    if r.status_code != 200:
                        continue
                    for item in r.json().get("data", []):
                        d = item.get("d", [])
                        if len(d) < 4 or d[0] is None or d[1] is None:
                            continue
                        hk = str(d[0]).strip().upper()
                        fiyat = float(d[1])
                        degisim = float(d[2] or 0.0)
                        rel_h = float(d[3] or 0.0)

                        guncel_harita[hk] = (fiyat, degisim)
                        tur_sayisi = gunluk_tur_sayaci.get(hk, 0)

                        if hk not in pusu_kayitlari and tur_sayisi < MAX_GUNLUK_TUR:
                            hedef_alis = round(fiyat * (1 - PUSU_DUSUS_ORANI / 100), 2)
                            pusu_kayitlari[hk] = {
                                "giris_fiyat": fiyat,
                                "hedef_alis": hedef_alis,
                                "durum": "PUSU_BEKLIYOR",
                                "alis_fiyat": 0.0,
                                "kar_hedef": 0.0,
                            }
                            brut_not = "\n🚫 <b>DİKKAT: BRÜT TAKAS (Aynı gün satılamaz!)</b>" if hk in brut_set else ""
                            telegram_mesaj_gonder(
                                f"📡 <b>YENİ TARAMA SİNYALİ ({strateji_adi})</b>\n"
                                f"💎 Hisse: <b>#{hk}</b> | Fiyat: <b>{fiyat:.2f} ₺</b> (%{degisim:+.2f})\n"
                                f"📊 Hacim: {rel_h:.1f}x | 🎯 Pusu Alım Hedefi (-%{PUSU_DUSUS_ORANI}): <b>{hedef_alis:.2f} ₺</b>{brut_not}"
                            )

                for hk, kayit in list(pusu_kayitlari.items()):
                    if hk not in guncel_harita:
                        continue
                    gf, _ = guncel_harita[hk]
                    tur_no = gunluk_tur_sayaci.get(hk, 0) + 1

                    if kayit["durum"] == "PUSU_BEKLIYOR" and gf <= kayit["hedef_alis"]:
                        kayit["durum"] = "ALINDI_HEDEF_BEKLIYOR"
                        kayit["alis_fiyat"] = gf
                        kayit["kar_hedef"] = round(gf * (1 + KAR_AL_ORANI / 100), 2)
                        brut_not = "\n🚫 <b>BRÜT TAKAS UYARISI: Aynı gün satılamaz!</b>" if hk in brut_set else ""
                        telegram_mesaj_gonder(
                            f"🚨 <b>ALIM FIRSATI (Tur {tur_no}/{MAX_GUNLUK_TUR})</b>\n"
                            f"💎 <b>#{hk}</b> giriş fiyatından %{PUSU_DUSUS_ORANI} aşağı düştü!\n"
                            f"💵 Alım Bölgesi: <b>{gf:.2f} ₺</b> ➡️ 🎯 Hasat Hedefi (+%{KAR_AL_ORANI}): <b>{kayit['kar_hedef']:.2f} ₺</b>{brut_not}"
                        )

                    elif kayit["durum"] == "ALINDI_HEDEF_BEKLIYOR" and gf >= kayit["kar_hedef"]:
                        gunluk_tur_sayaci[hk] = tur_no
                        telegram_mesaj_gonder(
                            f"💰 <b>HASAT ZAMANI (Tur {tur_no}/{MAX_GUNLUK_TUR} Tamamlandı)</b>\n"
                            f"💎 <b>#{hk}</b> +%{KAR_AL_ORANI} kâr hedefine ulaştı! (<b>{gf:.2f} ₺</b>)"
                        )
                        del pusu_kayitlari[hk]

                for hk, (gf, _) in guncel_harita.items():
                    onceki = son_fiyatlar.get(hk, gf)
                    sicrama = ((gf - onceki) / onceki * 100) if onceki > 0 else 0.0
                    son_fiyatlar[hk] = gf
                    if abs(sicrama) >= 4.8 and hk not in gonderilen_devre:
                        gonderilen_devre.add(hk)
                        yon = "⚡ YUKARI DEVRE KESİCİ" if sicrama > 0 else "🔻 AŞAĞI DEVRE KESİCİ"
                        telegram_mesaj_gonder(f"{yon}: <b>#{hk}</b> ({gf:.2f} ₺) - 15 Dakika Bekleme Başladı!")

        except Exception:
            pass
        time.sleep(5)

class SaglikKontrolHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if "/test" in self.path:
            basarili, detay = telegram_mesaj_gonder("✅ <b>TEST BAŞARILI!</b> sistem2028bot 7/24 aktif.")
            self.send_response(200)
            self.send_header("Content-type", "text/plain; charset=utf-8")
            self.end_headers()
            sonuc = f"BASARILI: {detay}" if basarili else f"HATA DETAYI: {detay}"
            self.wfile.write(sonuc.encode("utf-8"))
            return
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"BIST Telegram Robotu Aktif")
    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    t = threading.Thread(target=tarama_ve_alarm_dongusu, daemon=True)
    t.start()
    port = int(os.environ.get("PORT", 10000))
    HTTPServer(("0.0.0.0", port), SaglikKontrolHandler).serve_forever()
