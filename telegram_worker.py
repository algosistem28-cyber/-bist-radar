from datetime import datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import re
import threading
import time
import xml.etree.ElementTree as ET
import requests
import yfinance as yf
from ayarlar import STRATEJILER, TR_SAAT

TELEGRAM_BOT_TOKEN = "6411229537:AAFgf2ok1PfwKEf8OIvN2JHhZheRFYZITtM"
TELEGRAM_CHAT_ID = "1469786909"
TV_SESSION_ID = "ixhkuu86ag3cifm1ifdlo8qbgbd5anvn"

PUSU_DUSUS_ORANI = 1.5
KAR_AL_ORANI = 3.0
MAX_GUNLUK_TUR = 2

TV_SCAN_URL = "https://tradingview.com"
TV_HEADERS = {"User-Agent": "Mozilla/5.0"}

def telegram_mesaj_gonder(metin):
    url = f"https://telegram.org{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        requests.post(
            url,
            json={"chat_id": TELEGRAM_CHAT_ID, "text": metin, "parse_mode": "HTML"},
            timeout=10,
        )
    except Exception:
        pass

def brut_takas_listesi_getir():
    brut_set = set()
    rss_url = "https://google.com"
    try:
        r = requests.get(rss_url, headers=TV_HEADERS, timeout=8)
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

def bb50_yukari_kesiyor_mu(hisse_kodu, canli_fiyat):
    try:
        df = yf.download(f"{hisse_kodu}.IS", period="4mo", interval="1d", progress=False)
        if df.empty or len(df) < 51:
            return False
        kapanislar = df["Close"].squeeze().dropna()
        if len(kapanislar) < 51:
            return False
        dun_50 = kapanislar.iloc[-51:-1]
        dun_kapanis = float(kapanislar.iloc[-2])
        dun_bb_ust = float(dun_50.mean() + 2 * dun_50.std(ddof=0))
        bugun_49 = kapanislar.iloc[-50:-1].tolist() + [canli_fiyat]
        ort_50 = sum(bugun_49) / 50.0
        var_50 = sum((x - ort_50) ** 2 for x in bugun_49) / 50.0
        bugun_bb_ust = ort_50 + 2 * (var_50 ** 0.5)
        return (dun_kapanis <= dun_bb_ust) and (canli_fiyat > bugun_bb_ust)
    except Exception:
        return False

def tarama_ve_alarm_dongusu():
    cookies = {"sessionid": TV_SESSION_ID} if TV_SESSION_ID else {}
    aktif_gun = ""
    pusu_kayitlari = {}
    gunluk_tur_sayaci = {}
    son_fiyatlar = {}
    gonderilen_devre = set()
    brut_set = set()
    son_brut_guncelleme = 0

    telegram_mesaj_gonder("🤖 <b>BIST 7/24 Telegram Alarm Robotu Başlatıldı!</b>\nUygulama kapalı olsa bile sinyaller, pusu alımları ve devre kesiciler anında buraya düşecektir.")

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
                        "range": [0, 40],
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

                        if "1. BALİNA TAKİBİ" in strateji_adi:
                            if not bb50_yukari_kesiyor_mu(hk, fiyat):
                                continue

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
