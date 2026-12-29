from datetime import datetime
import json
import os
import random
import re
import string
import threading
import time
import xml.etree.ElementTree as ET
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components
import websocket
import yfinance as yf
from ayarlar import STRATEJILER, TR_SAAT

TV_SESSION_ID = "ixhkuu86ag3cifm1ifdlo8qbgbd5anvn"
TV_SESSION_SIGN = "v3:JEInMCJI0/C2tfiSK1Hx0DHDGU5nsv91sKcwD7tZgjU="
PUSU_DUSUS_ORANI = 1.5
KAR_AL_ORANI = 3.0
MAX_GUNLUK_TUR = 2
HAFIZA_DOSYASI = "kalici_hafiza.json"

st.set_page_config(
    page_title="BIST AI Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
header[data-testid="stHeader"], footer, #MainMenu, [data-testid="stToolbar"],
[data-testid="stDecoration"], [data-testid="stStatusWidget"], .stDeployButton,
iframe[title*="badge"], div[class*="viewerBadge"], a[href*="streamlit.io"] {
    display: none !important;
}
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    background-color: #060b16 !important;
    background: radial-gradient(circle at top, #0c1930 0%, #060b16 65%, #040811 100%) !important;
    color: #e2e8f0 !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important;
}
.block-container { padding-top: 0.25rem !important; padding-bottom: 1rem !important; max-width: 980px !important; margin: 0 auto !important; }
.stButton > button, .stLinkButton > a { background: #0f1c33 !important; color: #e2e8f0 !important; border: 1px solid #1e3a5f !important; border-radius: 8px !important; font-weight: 700 !important; font-size: 11px !important; padding: 0.20rem 0.45rem !important; }
.stButton > button[kind="primary"] { background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%) !important; border: none !important; color: #ffffff !important; }
div[data-baseweb="select"] > div { background-color: #0d172a !important; color: #f8fafc !important; border: 1px solid #1e3a5f !important; border-radius: 8px !important; min-height: 30px !important; height: 30px !important; font-size: 11px !important; }
div[role="radiogroup"] { background-color: #0b1324 !important; padding: 4px 8px !important; border-radius: 9px !important; border: 1px solid #172542 !important; }
div[role="radiogroup"] label { color: #cbd5e1 !important; font-weight: 700 !important; font-size: 12px !important; }
.swipe-container { display: flex; overflow-x: auto; scroll-snap-type: x mandatory; -webkit-overflow-scrolling: touch; scrollbar-width: none; background: #0e182d; border: 1px solid #182947; border-radius: 12px; margin-bottom: 8px; }
.swipe-container::-webkit-scrollbar { display: none; }
.swipe-main { min-width: 100%; scroll-snap-align: start; padding: 10px 12px; box-sizing: border-box; }
.swipe-actions { scroll-snap-align: end; display: flex; align-items: stretch; flex-shrink: 0; }
.sw-btn { display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 0 12px; text-decoration: none !important; font-size: 10.5px; font-weight: 800; color: #ffffff !important; gap: 2px; min-width: 56px; }
.sw-analiz { background: #0284c7; } .sw-alarm { background: #d97706; } .sw-fav { background: #059669; } .sw-del { background: #dc2626; }
.ticker-alert-bar { background: linear-gradient(90deg, #0b192e 0%, #102a45 50%, #0b192e 100%); border: 1px solid #0284c7; border-radius: 9px; padding: 4px 9px; margin-bottom: 5px; font-size: 11.5px; font-weight: 700; color: #e0f2fe; }
.hacim-bandi { background: #0b1426; border: 1px solid #1e3a5f; border-radius: 9px; padding: 5px 10px; margin-bottom: 5px; display: flex; justify-content: space-between; align-items: center; font-size: 11px; flex-wrap: wrap; gap: 6px; }
.vt-logo { width: 34px; height: 34px; border-radius: 50%; object-fit: cover; background: #162542; border: 1px solid #263f6b; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 11.5px; color: #38bdf8; flex-shrink: 0; }
.badge-up { background: rgba(16, 185, 129, 0.16); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.35); padding: 2px 7px; border-radius: 6px; font-weight: 800; font-size: 11.5px; }
.badge-down { background: rgba(239, 68, 68, 0.16); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.35); padding: 2px 7px; border-radius: 6px; font-weight: 800; font-size: 11.5px; }
.pill-hacim { background: rgba(16, 185, 129, 0.14); border: 1px solid rgba(16, 185, 129, 0.4); color: #34d399; padding: 2px 7px; border-radius: 6px; font-size: 10.5px; font-weight: 800; display: inline-block; }
.pill-radar { background: rgba(56, 189, 248, 0.15); border: 1px solid rgba(56, 189, 248, 0.45); color: #38bdf8; padding: 2px 7px; border-radius: 6px; font-size: 10.5px; font-weight: 800; display: inline-block; }
.pill-brut { background: rgba(220, 38, 38, 0.25); border: 1px solid #ef4444; color: #fca5a5; padding: 2px 7px; border-radius: 6px; font-size: 10.5px; font-weight: 900; display: inline-block; }
.pill-pusu { background: rgba(245, 158, 11, 0.15); border: 1px solid rgba(245, 158, 11, 0.45); color: #fbbf24; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 800; margin-top: 5px; display: block; }
.pill-devre { background: rgba(239, 68, 68, 0.22); border: 1px solid #ef4444; color: #fca5a5; padding: 4px 8px; border-radius: 6px; font-size: 11px; font-weight: 900; margin-top: 5px; display: block; }
.ai-panel { background: linear-gradient(145deg, #0b1528 0%, #0f203d 100%); border: 1px solid #2563eb; border-left: 4px solid #38bdf8; border-radius: 12px; padding: 14px; margin: 6px 0 10px 0; }
.ai-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 7px; margin: 10px 0; }
.ai-metric { background: #081020; border: 1px solid #172a4a; border-radius: 8px; padding: 7px 10px; }
.derinlik-kutu { background: #081021; border: 1px solid #1e3a5f; border-radius: 10px; padding: 10px; margin: 8px 0; font-size: 12px; }
.news-row { background: #0d1629; border-bottom: 1px solid #16243d; padding: 9px 10px; border-radius: 8px; margin-bottom: 6px; }
</style>
""", unsafe_allow_html=True)

TV_SCAN_URL = "".join(["https://", "scanner.", "tradingview.", "com/turkey/scan"])
TV_FACADE_URL = "".join(["https://", "screener-facade.", "tradingview.", "com/screener-facade/api/v1/standalone-screener/scan?screener_key=stock&version=68"])
TV_WEB_URL = "".join(["https://", "tr.tradingview.", "com/"])
TV_WS_URL = "".join(["wss://", "data.tradingview.", "com/socket.io/websocket"])
TV_LOGO_BASE = "".join(["https://", "s3-symbol-logo.tradingview.", "com/"])
RADYO7_HTTPS_MP3 = "".join(["https://", "str.radyotvonline.", "net/radyo7"])
RADYO7_HTTPS_HLS = "".join(["https://", "moondigitaledge.radyotvonline.", "net/radyo7/playlist.m3u8"])
HLS_CDN_JS = "".join(["https://", "cdn.jsdelivr.", "net/npm/hls.js@latest"])
TV_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Origin": "https://tr.tradingview.com",
    "Referer": "https://tradingview.com",
}

def tv_cookies_getir():
    c = {}
    if TV_SESSION_ID:
        c["sessionid"] = TV_SESSION_ID
    if TV_SESSION_SIGN:
        c["sessionid_sign"] = TV_SESSION_SIGN
    return c

@st.cache_resource
def canli_ws_motorunu_baslat():
    motor = {
        "canli_veriler": {},
        "hedef_semboller": {"BIST:XU100", "BIST:XU030", "BIST:XU050", "BIST:XU030D1!", "FX:USDTRY"},
        "aktif_abonelikler": set(),
        "auth_token": "unauthorized_user_token",
    }

    def auth_token_yenile():
        try:
            r = requests.get(TV_WEB_URL, headers=TV_HEADERS, cookies=tv_cookies_getir(), timeout=12)
            m = re.search(r'"auth_token"\s*:\s*"([^"]+)"', r.text)
            if m:
                motor["auth_token"] = m.group(1)
        except Exception:
            pass

    def ws_paket_uret(fonksiyon, parametreler):
        icerik = json.dumps({"m": fonksiyon, "p": parametreler}, separators=(",", ":"))
        return f"~m~{len(icerik)}~m~{icerik}"

    def ws_dongusu():
        while True:
            try:
                auth_token_yenile()
                qs = "qs_" + "".join(random.choices(string.ascii_lowercase, k=12))
                ws = websocket.create_connection(
                    TV_WS_URL,
                    header=["Origin: https://tr.tradingview.com", "User-Agent: Mozilla/5.0"],
                    timeout=15,
                )
                ws.settimeout(2.0)
                ws.send(ws_paket_uret("set_auth_token", [motor["auth_token"]]))
                ws.send(ws_paket_uret("quote_create_session", [qs]))
                ws.send(ws_paket_uret("quote_set_fields", [qs, "lp", "ch", "chp", "volume", "high_price", "low_price"]))
                motor["aktif_abonelikler"] = set()

                while True:
                    yeni_semboller = list(motor["hedef_semboller"] - motor["aktif_abonelikler"])
                    if yeni_semboller:
                        ws.send(ws_paket_uret("quote_add_symbols", [qs] + yeni_semboller))
                        motor["aktif_abonelikler"].update(yeni_semboller)
                    try:
                        ham = ws.recv()
                        if not ham:
                            break
                        if ham.startswith("~m~"):
                            for p in re.split(r"~m~\d+~m~", ham):
                                if not p:
                                    continue
                                if p.startswith("~h~"):
                                    ws.send(f"~m~{len(p)}~m~{p}")
                                elif p.startswith("{"):
                                    veri = json.loads(p)
                                    if veri.get("m") == "qsd" and len(veri.get("p", [])) >= 2:
                                        bilgi = veri["p"][1]
                                        sem = bilgi.get("n")
                                        v = bilgi.get("v", {})
                                        if sem and v:
                                            mevcut = motor["canli_veriler"].get(sem, {})
                                            mevcut.update(v)
                                            motor["canli_veriler"][sem] = mevcut
                    except websocket.WebSocketTimeoutException:
                        continue
            except Exception:
                time.sleep(2)

    threading.Thread(target=ws_dongusu, daemon=True).start()
    return motor

WS_MOTOR = canli_ws_motorunu_baslat()

def ws_sembol_abone_ol(tam_sembol):
    WS_MOTOR["hedef_semboller"].add(tam_sembol)

def ws_canli_fiyat_uygula(d_satir):
    if not d_satir:
        return d_satir
    satir = list(d_satir)
    hk = str(satir[0]).strip().upper()
    tam_kod = f"BIST:{hk}"
    ws_sembol_abone_ol(tam_kod)
    canli = WS_MOTOR["canli_veriler"].get(tam_kod)
    if canli and canli.get("lp") is not None:
        satir[1] = float(canli["lp"])
        if canli.get("chp") is not None:
            satir[2] = float(canli["chp"])
        if canli.get("high_price") is not None:
            satir[4] = float(canli["high_price"])
        if canli.get("low_price") is not None:
            satir[5] = float(canli["low_price"])
        if canli.get("volume") is not None:
            satir[6] = float(canli["volume"])
            satir[11] = float(canli["volume"]) * float(satir[1])
    return satir
def kalici_hafiza_yukle():
    bugun_str = datetime.now(TR_SAAT).strftime("%Y-%m-%d")
    varsayilan = {
        "tarih": bugun_str,
        "favoriler": ["ORZAX", "ISSEN", "DEVA"],
        "pusu_kayitlari": {},
        "silinen_hisseler": [],
        "gunluk_tur_sayaci": {},
        "devre_kesiciler": {},
        "gonderilen_uyarilar": [],
        "alarmlar": {},
    }
    if os.path.exists(HAFIZA_DOSYASI):
        try:
            with open(HAFIZA_DOSYASI, "r", encoding="utf-8") as f:
                veri = json.load(f)
            if veri.get("tarih") != bugun_str:
                veri["tarih"] = bugun_str
                veri["pusu_kayitlari"] = {}
                veri["silinen_hisseler"] = []
                veri["gunluk_tur_sayaci"] = {}
                veri["devre_kesiciler"] = {}
                veri["gonderilen_uyarilar"] = []
            for k, v in varsayilan.items():
                if k not in veri:
                    veri[k] = v
            return veri
        except Exception:
            pass
    return varsayilan

def kalici_hafiza_kaydet(veri):
    try:
        with open(HAFIZA_DOSYASI, "w", encoding="utf-8") as f:
            json.dump(veri, f, ensure_ascii=False, indent=2)
    except Exception:
        pass

def tam_tl_formatla(tl_deger):
    if tl_deger is None or tl_deger <= 0:
        return "0 ₺"
    return f"{tl_deger:,.0f}".replace(",", ".") + " ₺"

def kisa_hacim_formatla(tl_deger):
    if tl_deger is None or tl_deger <= 0:
        return "0 ₺"
    if tl_deger >= 1_000_000_000_000:
        return "Canlı Akış"
    if tl_deger >= 1_000_000_000:
        return f"{tl_deger / 1_000_000_000:.2f} Mr ₺"
    elif tl_deger >= 1_000_000:
        return f"{tl_deger / 1_000_000:.1f} Mn ₺"
    return tam_tl_formatla(tl_deger)


def logo_html_uret(sembol, logoid=None):
    if logoid and str(logoid).strip() and str(logoid) != "None":
        img_url = f"{TV_LOGO_BASE}{logoid}--big.svg"
        return f'<img src="{img_url}" class="vt-logo" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';"><div class="vt-logo" style="display:none;">{sembol[:3]}</div>'
    return f'<div class="vt-logo">{sembol[:3]}</div>'

def tek_seferlik_sesli_uyari(uyari_kimligi, mesaj_metni):
    hafiza = st.session_state.kalici_veri
    if uyari_kimligi in hafiza["gonderilen_uyarilar"]:
        return
    hafiza["gonderilen_uyarilar"].append(uyari_kimligi)
    kalici_hafiza_kaydet(hafiza)

    if st.session_state.get("sessiz_mod", False):
        return
    st.toast(mesaj_metni)
    components.html("""
    <script>
      try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = 'sine';
        osc.frequency.setValueAtTime(880, ctx.currentTime);
        osc.frequency.setValueAtTime(1100, ctx.currentTime + 0.15);
        gain.gain.setValueAtTime(0.35, ctx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.01, ctx.currentTime + 0.45);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start();
        osc.stop(ctx.currentTime + 0.45);
      } catch(e) {}
    </script>
    """, height=0)

@st.cache_data(ttl=1800)
def otomatik_brut_takas_hisseleri_getir():
    brut_set = set()
    rss_url = "".join(["https://", "news.google.", "com/rss/search?q=brut+takas+tedbir+KAP+BIST&hl=tr&gl=TR&ceid=TR:tr"])
    try:
        r = requests.get(rss_url, headers=TV_HEADERS, timeout=8)
        if r.status_code == 200:
            root = ET.fromstring(r.content)
            for item in root.findall(".//item")[:20]:
                t_el = item.find("title")
                if t_el is not None and t_el.text:
                    metin = t_el.text.upper()
                    if "BRÜT TAKAS" in metin or "BRUT TAKAS" in metin:
                        kodlar = re.findall(r"\b[A-Z]{4,5}\b", metin)
                        for k in kodlar:
                            if k not in {"BIST", "KAP", "SPK", "BRUT", "TAKAS", "PAY", "EMIR", "TEDBIR", "HABER", "BORSA"}:
                                brut_set.add(k)
    except Exception:
        pass
    return brut_set

@st.cache_data(ttl=3600)
def tum_bist_hisse_listesi_getir():
    try:
        r = requests.post(
            TV_SCAN_URL,
            json={
                "filter": [{"left": "exchange", "operation": "equal", "right": "BIST"}, {"left": "type", "operation": "equal", "right": "stock"}],
                "markets": ["turkey"],
                "symbols": {"query": {"types": []}, "tickers": []},
                "columns": ["name", "description"],
                "sort": {"sortBy": "name", "sortOrder": "asc"},
                "range": [0, 700],
            },
            headers=TV_HEADERS,
            cookies=tv_cookies_getir(),
            timeout=10,
        )
        if r.status_code == 200:
            sonuc = []
            for item in r.json().get("data", []):
                d = item.get("d", [])
                if len(d) >= 2 and d[0]:
                    kod = str(d[0]).strip().upper()
                    ad = str(d[1] or kod).strip().upper()
                    sonuc.append(f"{kod} — {ad}")
            if sonuc:
                return sonuc
    except Exception:
        pass
    return ["THYAO — TÜRK HAVA YOLLARI", "ASELS — ASELSAN", "ISSEN — İŞBİR SENTETİK", "ORZAX — ORZAKS İLAÇ", "SASA — SASA POLYESTER", "EREGL — EREĞLİ DEMİR ÇELİK", "KCHOL — KOÇ HOLDİNG", "GARAN — GARANTİ BANKASI"]

@st.cache_data(ttl=300)
def canli_haberler_getir():
    piyasa_haber, hisse_haber = [], []
    kaynaklar = [
        ("piyasa", "".join(["https://", "news.google.", "com/rss/search?q=Borsa+Istanbul+OR+ekonomi+OR+enflasyon&hl=tr&gl=TR&ceid=TR:tr"])),
        ("hisse", "".join(["https://", "news.google.", "com/rss/search?q=KAP+bildirimi+OR+hisse+senedi+OR+BIST+sirket&hl=tr&gl=TR&ceid=TR:tr"])),
    ]
    for tur, url in kaynaklar:
        hedef_liste = piyasa_haber if tur == "piyasa" else hisse_haber
        try:
            r = requests.get(url, headers=TV_HEADERS, timeout=8)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for item in root.findall(".//item")[:10]:
                    t_el = item.find("title")
                    l_el = item.find("link")
                    d_el = item.find("pubDate")
                    if t_el is not None and t_el.text:
                        baslik = t_el.text.strip()
                        saat_str = d_el.text[17:22] if d_el is not None and d_el.text and len(d_el.text) >= 22 else "Güncel"
                        hedef_liste.append({
                            "baslik": baslik,
                            "link": l_el.text.strip() if l_el is not None and l_el.text else "".join(["https://", "www.kap.", "org.tr"]),
                            "saat": saat_str,
                        })
        except Exception:
            pass
    return piyasa_haber, hisse_haber

@st.cache_data(ttl=15)
def piyasa_hacimleri_getir():
    toplam_bist_tl, ilk30_tl, ilk50_tl = 0.0, 0.0, 0.0
    try:
        r_h = requests.post(
            TV_SCAN_URL,
            json={
                "filter": [{"left": "exchange", "operation": "equal", "right": "BIST"}, {"left": "type", "operation": "equal", "right": "stock"}],
                "markets": ["turkey"],
                "symbols": {"query": {"types": []}, "tickers": []},
                "columns": ["Value.Traded"],
                "sort": {"sortBy": "Value.Traded", "sortOrder": "desc"},
                "range": [0, 600],
            },
            headers=TV_HEADERS,
            cookies=tv_cookies_getir(),
            timeout=10,
        )
        if r_h.status_code == 200:
            vals = [float(x["d"][0] or 0.0) for x in r_h.json().get("data", []) if x.get("d")]
            toplam_bist_tl = sum(vals)
            ilk30_tl = sum(vals[:30])
            ilk50_tl = sum(vals[:50])
    except Exception:
        pass
    return toplam_bist_tl, ilk30_tl, ilk50_tl

def endeks_ve_kur_getir():
    toplam_bist_tl, ilk30_tl, ilk50_tl = piyasa_hacimleri_getir()
    veriler = {}
    ws_map = WS_MOTOR["canli_veriler"]

    for kod, h_val in [
        ("BIST:XU100", kisa_hacim_formatla(toplam_bist_tl)),
        ("BIST:XU030", kisa_hacim_formatla(ilk30_tl)),
        ("BIST:XU050", kisa_hacim_formatla(ilk50_tl)),
        ("BIST:XU030D1!", kisa_hacim_formatla(ilk30_tl)),
        ("FX:USDTRY", "Serbest Piyasa"),
    ]:
        ws_sembol_abone_ol(kod)
        v = ws_map.get(kod)
        if v and v.get("lp") is not None:
            f_val = float(v["lp"])
            d_val = float(v.get("chp") or 0.0)
            if kod == "BIST:XU030D1!" and v.get("volume"):
                h_val = kisa_hacim_formatla(float(v["volume"]) * f_val * 10)
            veriler[kod] = {"fiyat": f_val, "degisim": d_val, "hacim": h_val}

    if "BIST:XU100" not in veriler:
        try:
            r = requests.post(
                TV_SCAN_URL,
                json={"symbols": {"tickers": ["BIST:XU100", "BIST:XU030", "BIST:XU050"], "query": {"types": []}}, "columns": ["name", "close", "change"]},
                headers=TV_HEADERS,
                cookies=tv_cookies_getir(),
                timeout=8,
            )
            if r.status_code == 200:
                for item in r.json().get("data", []):
                    s = item.get("s", "")
                    d = item.get("d", [])
                    if s not in veriler and len(d) >= 3 and d[1] is not None:
                        veriler[s] = {"fiyat": float(d[1]), "degisim": float(d[2] or 0.0), "hacim": kisa_hacim_formatla(toplam_bist_tl)}
        except Exception:
            pass

    return veriler

KOLON_LISTESI = [
    "name", "close", "change", "relative_volume_10d_calc",
    "high", "low", "volume", "ChaikinMoneyFlow",
    "MoneyFlow", "RSI", "VWAP", "Value.Traded", "description", "logoid"
]

@st.cache_data(ttl=10)
def ham_tek_hisse_cek(sembol):
    temiz = sembol.strip().upper().replace("#", "")
    try:
        r = requests.post(
            TV_SCAN_URL,
            json={"symbols": {"tickers": [f"BIST:{temiz}"], "query": {"types": []}}, "columns": KOLON_LISTESI},
            headers=TV_HEADERS,
            cookies=tv_cookies_getir(),
            timeout=10,
        )
        if r.status_code == 200:
            data = r.json().get("data", [])
            if data and len(data[0].get("d", [])) >= 14:
                return data[0]["d"]
    except Exception:
        pass
    return None

def tek_hisse_sorgula(sembol):
    ham = ham_tek_hisse_cek(sembol)
    return ws_canli_fiyat_uygula(ham)

@st.cache_data(ttl=10)
def ham_coklu_hisse_cek(sembol_tuple):
    if not sembol_tuple:
        return []
    tickers = [f"BIST:{s.strip().upper()}" for s in sembol_tuple]
    try:
        r = requests.post(
            TV_SCAN_URL,
            json={"symbols": {"tickers": tickers, "query": {"types": []}}, "columns": KOLON_LISTESI},
            headers=TV_HEADERS,
            cookies=tv_cookies_getir(),
            timeout=10,
        )
        if r.status_code == 200:
            return [item["d"] for item in r.json().get("data", []) if len(item.get("d", [])) >= 14]
    except Exception:
        pass
    return []

def coklu_hisse_sorgula(sembol_listesi):
    ham_liste = ham_coklu_hisse_cek(tuple(sembol_listesi))
    return [ws_canli_fiyat_uygula(d) for d in ham_liste]

@st.cache_data(ttl=15)
def piyasa_liderlerini_getir():
    temel_filtre = [
        {"left": "exchange", "operation": "equal", "right": "BIST"},
        {"left": "type", "operation": "equal", "right": "stock"},
    ]
    def liste_cek(sort_col, sort_order):
        sorgu = {
            "filter": temel_filtre,
            "options": {"lang": "tr"},
            "markets": ["turkey"],
            "symbols": {"query": {"types": []}, "tickers": []},
            "columns": KOLON_LISTESI,
            "sort": {"sortBy": sort_col, "sortOrder": sort_order},
            "range": [0, 30],
        }
        try:
            r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, cookies=tv_cookies_getir(), timeout=12)
            if r.status_code == 200:
                return [ws_canli_fiyat_uygula(item["d"]) for item in r.json().get("data", []) if len(item.get("d", [])) >= 14]
        except Exception:
            pass
        return []
    return liste_cek("change", "desc"), liste_cek("change", "asc"), liste_cek("Value.Traded", "desc")

@st.cache_data(ttl=8)
def ham_tarama_cek():
    tum_veriler, eslesme_sayaci = {}, {}
    cerez = tv_cookies_getir()
    for strateji_adi, filtreler in STRATEJILER.items():
        sorgu = {
            "filter": filtreler,
            "options": {"lang": "tr"},
            "markets": ["turkey"],
            "symbols": {"query": {"types": []}, "tickers": []},
            "columns": KOLON_LISTESI,
            "sort": {"sortBy": "relative_volume_10d_calc", "sortOrder": "desc"},
            "range": [0, 60],
        }
        try:
            r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, cookies=cerez, timeout=15)
            if r.status_code != 200:
                tum_veriler[strateji_adi] = []
                continue
            onayli_liste = []
            for item in r.json().get("data", []):
                d = item.get("d", [])
                if len(d) < 14 or d[0] is None or d[1] is None:
                    continue
                hisse = str(d[0]).strip().upper()
                onayli_liste.append(d)
                eslesme_sayaci[hisse] = eslesme_sayaci.get(hisse, 0) + 1
            tum_veriler[strateji_adi] = onayli_liste
        except Exception:
            tum_veriler[strateji_adi] = []
    return tum_veriler, eslesme_sayaci

    tum_veriler, eslesme_sayaci = {}, {}
    cerez = tv_cookies_getir()
    for strateji_adi, filtreler in STRATEJILER.items():
        sorgu = {
            "columns": [{"id": "TickerUniversal", "params": {}}],
            "market_settings": {"markets": ["turkey"], "is_primary_listing": False},
            "scanner_product_label": "popup-screener-stock",
            "sort": {"sortBy": {"id": "Volume", "params": {"resolution": "TimeResolution1D"}}, "sortOrder": "desc"},
            "range": [0, 100],
            "lang": "tr",
            "filters": filtreler,
        }
        try:
            r = requests.post(TV_FACADE_URL, json=sorgu, headers=TV_HEADERS, cookies=cerez, timeout=15)
            if r.status_code != 200:
                tum_veriler[strateji_adi] = []
                continue
            bulunan_kodlar = []
            for item in r.json().get("data", []):
                sem_tam = str(item.get("s", ""))
                if ":" in sem_tam:
                    hk = sem_tam.split(":")[-1].strip().upper()
                    if hk and hk not in bulunan_kodlar:
                        bulunan_kodlar.append(hk)
            onayli_liste = ham_coklu_hisse_cek(tuple(bulunan_kodlar)) if bulunan_kodlar else []
            for d in onayli_liste:
                hk = str(d[0]).strip().upper()
                eslesme_sayaci[hk] = eslesme_sayaci.get(hk, 0) + 1
            tum_veriler[strateji_adi] = onayli_liste
        except Exception:
            tum_veriler[strateji_adi] = []
    return tum_veriler, eslesme_sayaci

def canli_tarama_yap():
    ham_tum, eslesme = ham_tarama_cek()
    canli_tum = {}
    for s_adi, s_liste in ham_tum.items():
        canli_tum[s_adi] = [ws_canli_fiyat_uygula(d) for d in s_liste]
    return canli_tum, eslesme

def kapsamli_ai_analizi_uret(fiyat, degisim, rel_hacim, cmf, mfi, rsi, vwap, stop, alici_orani, onay_sayisi=1):
    puan = 50
    guclu, riskler = [], []

    if onay_sayisi >= 3:
        puan += 18
        guclu.append("3 özel tarama modülünden tam teyit aldı")
    elif onay_sayisi == 2:
        puan += 10
        guclu.append("2 farklı tarama modülünün kesişiminde yer alıyor")

    if rel_hacim >= 2.5:
        puan += 13
        guclu.append(f"işlem hacmi 10 günlük ortalamasının {rel_hacim:.2f} katına çıkarak yüksek kurumsal talep gördü")
    elif rel_hacim >= 1.4:
        puan += 7
        guclu.append(f"ortalamanın {rel_hacim:.2f} katı hacim artışıyla destekleniyor")

    if cmf >= 0.15:
        puan += 9
        guclu.append(f"para akışı (+{cmf:.2f} CMF) güçlü net alım yönünde")
    elif cmf < -0.05:
        puan -= 9
        riskler.append(f"net para çıkışı ({cmf:.2f} CMF) izleniyor")

    if alici_orani >= 75:
        puan += 9
        guclu.append(f"gün içi tahta kontrolü %{alici_orani} oranında alıcıların elinde")
    elif alici_orani < 45:
        puan -= 10
        riskler.append(f"gün içi satıcı baskısı (%{100 - alici_orani}) ağırlıkta")

    if 52 <= rsi <= 70:
        puan += 6
        guclu.append(f"RSI ({rsi}) ve MFI ({mfi}) sağlıklı yükseliş momentumunda")
    elif rsi > 75:
        puan -= 7
        riskler.append(f"RSI ({rsi}) aşırı alım bölgesinde; kısa vadeli düzeltme riski var")

    maliyet_fark = ((fiyat - vwap) / vwap * 100) if vwap > 0 else 0.0
    if fiyat > vwap:
        puan += 6
        guclu.append(f"fiyat tahtacı ağırlıklı maliyetinin ({vwap:.2f} ₺) %{maliyet_fark:.1f} üzerinde kalıcı")
    else:
        puan -= 8
        riskler.append(f"fiyat tahtacı maliyetinin ({vwap:.2f} ₺) altında zayıf seyrediyor")

    puan = max(10, min(99, puan))
    hedef_1 = round(fiyat * 1.038, 2)
    hedef_2 = round(fiyat * 1.080, 2)

    if puan >= 80:
        karar = "🟢 ÇOK GÜÇLÜ ALIM İVMESİ (KURUMSAL DESTEKLİ)"
    elif puan >= 65:
        karar = "🟢 POZİTİF TREND (TAHTACI MALİYETİ ÜSTÜNDE)"
    elif puan >= 45:
        karar = "🟡 DENGELİ / YAKIN İZLEME BÖLGESİ"
    else:
        karar = "🔴 SATIŞ BASKILI / RİSKLİ GÖRÜNÜM"

    yorum = (", ".join(guclu).capitalize() + ".") if guclu else "Teknik göstergeler dengeli ve yatay seyrediyor."
    uyari = (" ⚠️ Dikkat Edilmesi Gerekenler: " + "; ".join(riskler) + ".") if riskler else f" 🛡️ Strateji: {vwap:.2f} ₺ tahtacı maliyeti üzerinde tutundukça {stop:.2f} ₺ kesin stop seviyesiyle {hedef_1:.2f} ₺ ve {hedef_2:.2f} ₺ dirençleri takip edilebilir."
    return puan, karar, yorum + uyari, hedef_1, hedef_2

@st.cache_data(ttl=60)
def sade_vwma_mum_grafigi_ciz(sembol, zaman_secimi="Günlük", canli_fiyat=None):
    try:
        if zaman_secimi == "15 Dakika":
            df = yf.download(f"{sembol}.IS", period="5d", interval="15m", progress=False)
        elif zaman_secimi == "1 Saat":
            df = yf.download(f"{sembol}.IS", period="1mo", interval="60m", progress=False)
        else:
            df = yf.download(f"{sembol}.IS", period="4mo", interval="1d", progress=False)

        if df.empty:
            return None
        if hasattr(df.columns, "levels"):
            df.columns = [c[0] for c in df.columns]
        df = df.dropna(subset=["Close", "Volume"])

        pv = df["Close"] * df["Volume"]
        df["VWMA20"] = pv.rolling(20).sum() / df["Volume"].rolling(20).sum()
        df["SMA20"] = df["Close"].rolling(20).mean()
        df["BB_UP"] = df["SMA20"] + 2 * df["Close"].rolling(20).std()
        df["BB_LOW"] = df["SMA20"] - 2 * df["Close"].rolling(20).std()

        son_fiyat = float(canli_fiyat) if (canli_fiyat and canli_fiyat > 0) else float(df["Close"].iloc[-1])

        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
            name="Fiyat", increasing_line_color="#10b981", decreasing_line_color="#ef4444",
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df["VWMA20"], line=dict(color="#f59e0b", width=2.2), name="🐋 Hacim Ağırlıklı Ort. (VWMA)"
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_UP"], line=dict(color="rgba(56,189,248,0.45)", width=1, dash="dot"), name="BB Üst"
        ))
        fig.add_trace(go.Scatter(
            x=df.index, y=df["BB_LOW"], line=dict(color="rgba(56,189,248,0.45)", width=1, dash="dot"), name="BB Alt"
        ))

        fig.add_hline(
            y=son_fiyat,
            line_dash="dash",
            line_color="#38bdf8",
            line_width=1.8,
            annotation_text=f"  💰 {son_fiyat:,.2f} ₺  ",
            annotation_position="top right",
            annotation_font=dict(size=13, color="#ffffff", family="Arial Black"),
            annotation_bgcolor="#0284c7",
            annotation_bordercolor="#38bdf8",
            annotation_borderwidth=1,
        )

        fig.update_layout(
            title=f"📈 #{sembol} • {son_fiyat:,.2f} ₺ ({zaman_secimi})",
            template="plotly_dark",
            paper_bgcolor="#081021",
            plot_bgcolor="#0c162b",
            height=410,
            margin=dict(l=8, r=52, t=40, b=8),
            xaxis_rangeslider_visible=False,
            dragmode="pan",
            yaxis=dict(
                side="right",
                tickformat=",.2f",
                ticksuffix=" ₺",
                tickfont=dict(size=11.5, color="#e2e8f0"),
                gridcolor="rgba(148,163,184,0.12)",
            ),
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        )
        return fig
    except Exception:
        return None
if "kalici_veri" not in st.session_state:
    st.session_state.kalici_veri = kalici_hafiza_yukle()

hafiza = st.session_state.kalici_veri

qp = st.query_params
if "favs" in qp and qp["favs"]:
    url_favs = [x.strip().upper() for x in qp["favs"].split(",") if x.strip()]
    if url_favs != hafiza["favoriler"]:
        hafiza["favoriler"] = url_favs
        kalici_hafiza_kaydet(hafiza)

if "hid" in qp and qp["hid"]:
    url_hid = [x.strip().upper() for x in qp["hid"].split(",") if x.strip()]
    for h_item in url_hid:
        if h_item not in hafiza["silinen_hisseler"]:
            hafiza["silinen_hisseler"].append(h_item)
            hafiza["pusu_kayitlari"].pop(h_item, None)
    kalici_hafiza_kaydet(hafiza)

if "islenen_komut_id" not in st.session_state:
    st.session_state.islenen_komut_id = ""
if "aktif_sayfa" not in st.session_state:
    st.session_state.aktif_sayfa = "🏠 Anasayfa"
if "sessiz_mod" not in st.session_state:
    st.session_state.sessiz_mod = False
if "arama_acik" not in st.session_state:
    st.session_state.arama_acik = False
if "son_fiyat_hafiza" not in st.session_state:
    st.session_state.son_fiyat_hafiza = {}

def url_durumunu_senkronize_et():
    st.query_params.clear()
    if hafiza["favoriler"]:
        st.query_params["favs"] = ",".join(hafiza["favoriler"])
    if hafiza["silinen_hisseler"]:
        st.query_params["hid"] = ",".join(hafiza["silinen_hisseler"])

def url_param_eki_getir():
    ek = ""
    if hafiza["favoriler"]:
        ek += f"&favs={','.join(hafiza['favoriler'])}"
    if hafiza["silinen_hisseler"]:
        ek += f"&hid={','.join(hafiza['silinen_hisseler'])}"
    return ek

if "sw_act" in qp and "sw_sym" in qp:
    komut_id = f"{qp.get('sw_act')}_{qp.get('sw_sym')}_{qp.get('sw_ts', '')}"
    if komut_id != st.session_state.islenen_komut_id:
        st.session_state.islenen_komut_id = komut_id
        act = str(qp["sw_act"]).strip().lower()
        sym = str(qp["sw_sym"]).strip().upper()

        if act == "sessiz_toggle":
            st.session_state.sessiz_mod = not st.session_state.sessiz_mod
            st.toast("🔕 Sesli Bildirimler Susturuldu" if st.session_state.sessiz_mod else "🔔 Sesli Bildirimler Açıldı")
        elif act == "arama_toggle":
            st.session_state.arama_acik = not st.session_state.arama_acik
        elif act == "hisse_gizle":
            hafiza["pusu_kayitlari"].pop(sym, None)
            if sym not in hafiza["silinen_hisseler"]:
                hafiza["silinen_hisseler"].append(sym)
            kalici_hafiza_kaydet(hafiza)
            st.toast(f"🗑️ #{sym} listeden kalıcı olarak silindi!")
        else:
            bulunan_sw = tek_hisse_sorgula(sym)
            if act == "analiz" and bulunan_sw:
                st.session_state.secili_veri = bulunan_sw
                st.session_state.aktif_sayfa = "📊 Analiz Detay"
            elif act == "alarm" and bulunan_sw:
                f_val = float(bulunan_sw[1] or 0.0)
                hafiza["alarmlar"][sym] = round(f_val * 1.03, 2)
                kalici_hafiza_kaydet(hafiza)
                st.toast(f"🔔 #{sym} için {round(f_val * 1.03, 2)} ₺ hedef alarmı kuruldu!")
            elif act == "ekle":
                if sym not in hafiza["favoriler"]:
                    hafiza["favoriler"].append(sym)
                    kalici_hafiza_kaydet(hafiza)
                    st.toast(f"⭐ #{sym} Favorilere kalıcı olarak eklendi!")
            elif act == "cikar":
                hafiza["favoriler"] = [x for x in hafiza["favoriler"] if x != sym]
                kalici_hafiza_kaydet(hafiza)
                st.toast(f"🗑️ #{sym} Favorilerden kalıcı olarak silindi!")
    url_durumunu_senkronize_et()

endeksler = endeks_ve_kur_getir()
xu100 = endeksler.get("BIST:XU100", {"fiyat": 0.0, "degisim": 0.0, "hacim": "Veri Bekleniyor"})
viop30 = endeksler.get("BIST:XU030D1!", {"fiyat": 0.0, "degisim": 0.0, "hacim": "Veri Bekleniyor"})

viop_renk = "#34d399" if viop30["degisim"] >= 0 else "#f87171"
viop_arti = "+" if viop30["degisim"] > 0 else ""
sessiz_bg = "#7f1d1d" if st.session_state.sessiz_mod else "#064e3b"
sessiz_border = "#ef4444" if st.session_state.sessiz_mod else "#10b981"
sessiz_yazi = "🔕" if st.session_state.sessiz_mod else "🔔"
ts_bar = int(datetime.now().timestamp())
u_eki = url_param_eki_getir()

components.html(f"""
<div style="background:linear-gradient(90deg, #081224 0%, #0d1f3d 100%); border:1px solid #1e3a5f; border-radius:10px; padding:5px 8px; display:flex; justify-content:space-between; align-items:center; font-family:sans-serif; color:#f8fafc; gap:4px; flex-wrap:nowrap;">
  <div style="display:flex; align-items:center; gap:5px; flex-shrink:0;">
    <span id="led_clock" style="font-family:'Courier New', monospace; font-size:13px; font-weight:900; color:#34d399; background:#040811; padding:3px 6px; border-radius:6px; border:1px solid #10b981;">00:00:00</span>
    <button id="r7_btn" onclick="togglePersistentRadyo7()" style="background:#059669; color:#ffffff; border:none; border-radius:6px; padding:4px 7px; font-size:11px; font-weight:800; cursor:pointer;">📻 Radyo 7 ▶</button>
    <span style="background:#0f172a; border:1px solid #334155; border-radius:6px; padding:3px 6px; font-size:10px; font-weight:800; color:#e2e8f0;">
      ⚡ VİOP: {viop30['fiyat']:,.0f} <span style="color:{viop_renk};">({viop_arti}{viop30['degisim']:.2f}%)</span>
    </span>
  </div>
  <div style="display:flex; align-items:center; gap:4px; flex-shrink:0;">
    <a href="?sw_act=arama_toggle&sw_sym=ALL&sw_ts={ts_bar}{u_eki}" target="_self" title="Hisse Ara" style="background:#0f172a; color:#38bdf8; text-decoration:none; border:1px solid #1e3a5f; border-radius:6px; padding:4px 7px; font-size:11px; font-weight:800;">🔍</a>
    <a href="?sw_act=sessiz_toggle&sw_sym=ALL&sw_ts={ts_bar}{u_eki}" target="_self" title="Ses Aç/Kapat" style="background:{sessiz_bg}; color:#ffffff; text-decoration:none; border:1px solid {sessiz_border}; border-radius:6px; padding:4px 7px; font-size:11px; font-weight:800;">{sessiz_yazi}</a>
    <a href="?sw_act=refresh&sw_sym=ALL&sw_ts={ts_bar}{u_eki}" target="_self" title="Yenile" style="background:#1e293b; color:#38bdf8; text-decoration:none; border:1px solid #334155; border-radius:6px; padding:4px 7px; font-size:11px; font-weight:800;">↻</a>
  </div>
</div>
<script>
  function updateClock() {{
    const now = new Date();
    const t = now.toLocaleTimeString('tr-TR', {{ timeZone: 'Europe/Istanbul', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }});
    const el = document.getElementById('led_clock');
    if (el) el.textContent = t;
  }}
  setInterval(updateClock, 1000);
  updateClock();

  function getParentDoc() {{
    try {{ return window.parent.document; }} catch (e) {{ return document; }}
  }}
  function syncBtnState() {{
    const pDoc = getParentDoc();
    const pAudio = pDoc.getElementById('persistent_radyo7_audio');
    const btn = document.getElementById('r7_btn');
    if (pAudio && !pAudio.paused && btn) {{
      btn.textContent = "📻 Radyo 7 ⏸";
      btn.style.background = "#dc2626";
    }}
  }}
  syncBtnState();

  function togglePersistentRadyo7() {{
    const pDoc = getParentDoc();
    const btn = document.getElementById('r7_btn');
    let pAudio = pDoc.getElementById('persistent_radyo7_audio');
    if (!pAudio) {{
      pAudio = pDoc.createElement('audio');
      pAudio.id = 'persistent_radyo7_audio';
      pAudio.setAttribute('playsinline', '');
      pDoc.body.appendChild(pAudio);
    }}
    if (pAudio.paused) {{
      btn.textContent = "⏳...";
      const hlsUrl = "{RADYO7_HTTPS_HLS}";
      const mp3Url = "{RADYO7_HTTPS_MP3}";
      if (!pDoc.getElementById('hls_lib_script')) {{
        const sc = pDoc.createElement('script');
        sc.id = 'hls_lib_script';
        sc.src = "{HLS_CDN_JS}";
        sc.onload = function() {{ startStream(pAudio, btn, hlsUrl, mp3Url); }};
        sc.onerror = function() {{ pAudio.src = mp3Url; pAudio.play(); btn.textContent = "📻 Radyo 7 ⏸"; btn.style.background = "#dc2626"; }};
        pDoc.head.appendChild(sc);
      }} else {{
        startStream(pAudio, btn, hlsUrl, mp3Url);
      }}
    }} else {{
      pAudio.pause();
      btn.textContent = "📻 Radyo 7 ▶";
      btn.style.background = "#059669";
    }}
  }}
  function startStream(audioEl, btnEl, hlsUrl, mp3Url) {{
    const pWin = window.parent || window;
    if (pWin.Hls && pWin.Hls.isSupported()) {{
      if (!pWin._r7Hls) {{
        pWin._r7Hls = new pWin.Hls();
        pWin._r7Hls.loadSource(hlsUrl);
        pWin._r7Hls.attachMedia(audioEl);
      }}
      audioEl.play().then(() => {{
        btnEl.textContent = "📻 Radyo 7 ⏸";
        btnEl.style.background = "#dc2626";
      }}).catch(() => {{
        audioEl.src = mp3Url;
        audioEl.play();
        btnEl.textContent = "📻 Radyo 7 ⏸";
        btnEl.style.background = "#dc2626";
      }});
    }} else {{
      audioEl.src = hlsUrl;
      audioEl.play().catch(() => {{
        audioEl.src = mp3Url;
        audioEl.play();
      }});
      btnEl.textContent = "📻 Radyo 7 ⏸";
      btnEl.style.background = "#dc2626";
    }}
  }}
</script>
""", height=44)

xu100_renk = "#34d399" if xu100["degisim"] >= 0 else "#f87171"
xu100_arti = "+" if xu100["degisim"] > 0 else ""

st.markdown(f"""
<div class="hacim-bandi">
  <div>
    <span style="font-weight:800; color:#f8fafc;">🏛️ BIST 100:</span>
    <span style="font-weight:800; color:#38bdf8;">{xu100['fiyat']:,.1f}</span>
    <span style="color:{xu100_renk}; font-weight:800;">({xu100_arti}{xu100['degisim']:.2f}%)</span>
  </div>
  <div>
    <span style="color:#94a3b8;">💰 BIST:</span> <b style="color:#34d399;">{xu100['hacim']}</b>
    <span style="color:#475569; margin:0 4px;">|</span>
    <span style="color:#94a3b8;">⚡ VİOP:</span> <b style="color:#fbbf24;">{viop30['hacim']}</b>
  </div>
</div>
""", unsafe_allow_html=True)

if st.session_state.aktif_sayfa != "🏠 Anasayfa":
    if st.button("⬅️ Ana Ekrana Geri Dön", use_container_width=True, type="primary"):
        st.session_state.aktif_sayfa = "🏠 Anasayfa"
        st.rerun()

def canli_pusu_ve_devre_motorunu_islet(tum_veriler, takip_verileri, brut_set):
    simdi_ts = datetime.now(TR_SAAT).timestamp()
    tarama_hisse_seti = set()
    degisiklik_var = False

    for strateji_adi, s_liste in tum_veriler.items():
        for d in s_liste:
            hk = str(d[0]).strip().upper()
            fiyat = float(d[1] or 0.0)
            degisim = float(d[2] or 0.0)
            tarama_hisse_seti.add(hk)

            tur_sayisi = hafiza["gunluk_tur_sayaci"].get(hk, 0)
            if (
                hk not in hafiza["pusu_kayitlari"]
                and hk not in hafiza["silinen_hisseler"]
                and tur_sayisi < MAX_GUNLUK_TUR
            ):
                hafiza["pusu_kayitlari"][hk] = {
                    "giris_fiyat": fiyat,
                    "giris_degisim": degisim,
                    "hedef_alis": round(fiyat * (1 - PUSU_DUSUS_ORANI / 100), 2),
                    "durum": "PUSU_BEKLIYOR",
                    "alis_fiyat": 0.0,
                    "kar_hedef": 0.0,
                    "strateji": strateji_adi,
                }
                degisiklik_var = True

    guncel_harita = {}
    for s_liste in tum_veriler.values():
        for d in s_liste:
            guncel_harita[str(d[0]).strip().upper()] = (float(d[1] or 0.0), float(d[2] or 0.0))
    for d in takip_verileri:
        guncel_harita[str(d[0]).strip().upper()] = (float(d[1] or 0.0), float(d[2] or 0.0))

    for hk, kayit in list(hafiza["pusu_kayitlari"].items()):
        if hk not in guncel_harita:
            continue
        guncel_f, _ = guncel_harita[hk]
        tur_no = hafiza["gunluk_tur_sayaci"].get(hk, 0) + 1

        if kayit["durum"] == "PUSU_BEKLIYOR":
            if guncel_f <= kayit["hedef_alis"]:
                kayit["durum"] = "ALINDI_HEDEF_BEKLIYOR"
                kayit["alis_fiyat"] = guncel_f
                kayit["kar_hedef"] = round(guncel_f * (1 + KAR_AL_ORANI / 100), 2)
                degisiklik_var = True
                brut_uyari = " ⚠️ DİKKAT: BRÜT TAKASTA (Aynı gün satılamaz)!" if hk in brut_set else ""
                tek_seferlik_sesli_uyari(
                    f"ALIM_{hk}_TUR{tur_no}",
                    f"🚨 ALIM FIRSATI: #{hk} giriş fiyatından %{PUSU_DUSUS_ORANI} aşağı düştü ({guncel_f:.2f} ₺)!{brut_uyari}",
                )

        elif kayit["durum"] == "ALINDI_HEDEF_BEKLIYOR":
            if guncel_f >= kayit["kar_hedef"]:
                hafiza["gunluk_tur_sayaci"][hk] = tur_no
                degisiklik_var = True
                tek_seferlik_sesli_uyari(
                    f"SATIS_{hk}_TUR{tur_no}",
                    f"💰 HASAT ZAMANI: #{hk} +%{KAR_AL_ORANI} kâr hedefine ulaştı ({guncel_f:.2f} ₺)!",
                )
                del hafiza["pusu_kayitlari"][hk]

    izlenen_tumu = tarama_hisse_seti.union(set(hafiza["favoriler"]))
    for hk in izlenen_tumu:
        if hk not in guncel_harita:
            continue
        guncel_f, _ = guncel_harita[hk]
        onceki_f = st.session_state.son_fiyat_hafiza.get(hk, guncel_f)
        anlik_sicrama = ((guncel_f - onceki_f) / onceki_f * 100) if onceki_f > 0 else 0.0
        st.session_state.son_fiyat_hafiza[hk] = guncel_f

        if abs(anlik_sicrama) >= 4.8:
            if hk not in hafiza["devre_kesiciler"]:
                yon = "⚡ YUKARI DEVRE KESİCİ" if anlik_sicrama > 0 else "🔻 AŞAĞI DEVRE KESİCİ"
                hafiza["devre_kesiciler"][hk] = {"yon": yon, "baslangic_ts": simdi_ts}
                degisiklik_var = True
                tek_seferlik_sesli_uyari(
                    f"DEVRE_{hk}_TEK",
                    f"{yon}: #{hk} ({guncel_f:.2f} ₺) - 15 Dakika Geri Sayım Başladı!",
                )

    for hk, dk_bilgi in list(hafiza["devre_kesiciler"].items()):
        if simdi_ts - dk_bilgi["baslangic_ts"] >= 900:
            del hafiza["devre_kesiciler"][hk]
            degisiklik_var = True

    if degisiklik_var:
        kalici_hafiza_kaydet(hafiza)
@st.fragment(run_every=3)
def canli_terminal_govdesi():
    simdi_tr = datetime.now(TR_SAAT)
    saat_etiketi = simdi_tr.strftime("%H:%M:%S")
    tum_veriler, eslesme_sayaci = canli_tarama_yap()
    takip_verileri = coklu_hisse_sorgula(hafiza["favoriler"])
    brut_set = otomatik_brut_takas_hisseleri_getir()
    u_eki = url_param_eki_getir()

    canli_pusu_ve_devre_motorunu_islet(tum_veriler, takip_verileri, brut_set)

    if st.session_state.get("arama_acik", False):
        tum_hisseler = tum_bist_hisse_listesi_getir()
        secilen_arama = st.selectbox(
            "Hisse Ara:",
            options=["🔍 Hisse yazın veya seçin (Örn: THYAO)..."] + tum_hisseler,
            index=0,
            label_visibility="collapsed",
        )
        if secilen_arama and not secilen_arama.startswith("🔍 Hisse yazın"):
            secilen_kod = secilen_arama.split("—")[0].strip().upper()
            if st.session_state.get("son_aranan_kod") != secilen_kod:
                st.session_state.son_aranan_kod = secilen_kod
                st.session_state.arama_acik = False
                bulunan = tek_hisse_sorgula(secilen_kod)
                if bulunan:
                    st.session_state.secili_veri = bulunan
                    st.session_state.aktif_sayfa = "📊 Analiz Detay"
                    st.rerun()

    tarama_uyari_parcalari = []
    gorulen_uyari = set()
    for s_adi, s_liste in tum_veriler.items():
        for item in s_liste[:8]:
            hk = str(item[0]).strip().upper()
            if hk not in gorulen_uyari and hk not in hafiza["silinen_hisseler"]:
                gorulen_uyari.add(hk)
                hf = float(item[1] or 0.0)
                hd = float(item[2] or 0.0)
                renk_kod = "#34d399" if hd >= 0 else "#f87171"
                arti_s = "+" if hd > 0 else ""
                tarama_uyari_parcalari.append(f"🚨 <b>#{hk}</b> {hf:.2f} ₺ (<span style='color:{renk_kod};'>{arti_s}%{hd:.2f}</span>)")

    if tarama_uyari_parcalari:
        kayan_uyari_html = " &nbsp;&nbsp;•&nbsp;&nbsp; ".join(tarama_uyari_parcalari)
        st.markdown(
            f'<div class="ticker-alert-bar"><marquee behavior="scroll" direction="left" scrollamount="5">📡 <b>TARAMA SİNYALLERİ:</b> &nbsp;&nbsp; {kayan_uyari_html}</marquee></div>',
            unsafe_allow_html=True,
        )

    nav_secenekler = ["🏠 Anasayfa", "🐋 Stratejiler", "🏆 Liderler 30", "🔔 Taramalarım"]
    if st.session_state.aktif_sayfa in nav_secenekler:
        secilen_sayfa = st.radio(
            "Menü:",
            nav_secenekler,
            index=nav_secenekler.index(st.session_state.aktif_sayfa),
            horizontal=True,
            label_visibility="collapsed",
        )
        if secilen_sayfa != st.session_state.aktif_sayfa:
            st.session_state.aktif_sayfa = secilen_sayfa
            st.rerun()
    else:
        secilen_sayfa = st.session_state.aktif_sayfa

    def sola_kaydirmali_hisse_satiri_ciz(d, kart_modu="tarama"):
        hisse = str(d[0]).strip().upper()
        fiyat = float(d[1] or 0.0)
        degisim = float(d[2] or 0.0)
        rel_hacim = float(d[3] or 0.0)
        lot = float(d[6] or 0.0)
        parasal_hacim = float(d[11]) if len(d) > 11 and d[11] is not None else (lot * fiyat)
        sirket_adi = str(d[12] or hisse).upper()
        logoid = d[13] if len(d) > 13 else None

        badge_cls = "badge-up" if degisim >= 0 else "badge-down"
        arti = "+" if degisim > 0 else ""
        logo_html = logo_html_uret(hisse, logoid)
        ts_now = int(datetime.now().timestamp())

        if kart_modu == "favori":
            aksiyon_butonlari = (
                f'<a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" class="sw-btn sw-analiz"><span>🤖</span><span>Analiz</span></a>'
                f'<a href="?sw_act=alarm&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" class="sw-btn sw-alarm"><span>🔔</span><span>Alarm</span></a>'
                f'<a href="?sw_act=cikar&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" class="sw-btn sw-del"><span>🗑️</span><span>Sil</span></a>'
            )
        else:
            aksiyon_butonlari = (
                f'<a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" class="sw-btn sw-analiz"><span>🤖</span><span>Analiz</span></a>'
                f'<a href="?sw_act=ekle&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" class="sw-btn sw-fav"><span>⭐</span><span>Ekle</span></a>'
                f'<a href="?sw_act=hisse_gizle&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" class="sw-btn sw-del"><span>🗑️</span><span>Sil</span></a>'
            )

        ekstra_rozetler = '<div style="display:flex; flex-wrap:wrap; gap:5px; margin-top:6px;">'
        ekstra_rozetler += f'<span class="pill-hacim">📊 Hacim: {kisa_hacim_formatla(parasal_hacim)} ({rel_hacim:.1f}x)</span>'

        if hisse in brut_set:
            ekstra_rozetler += '<span class="pill-brut">🚫 BRÜT TAKAS (Aynı Gün Satılamaz)</span>'

        pusu_bilgi = hafiza["pusu_kayitlari"].get(hisse)
        if pusu_bilgi:
            radar_fark = round(degisim - pusu_bilgi["giris_degisim"], 2)
            rf_arti = "+" if radar_fark >= 0 else ""
            ekstra_rozetler += f'<span class="pill-radar">🚀 Radar Kazancı: {rf_arti}%{radar_fark:.2f} (Giriş: %{pusu_bilgi["giris_degisim"]:.2f})</span>'
        ekstra_rozetler += '</div>'

        alt_durum_html = ""
        if pusu_bilgi:
            tur_no = hafiza["gunluk_tur_sayaci"].get(hisse, 0) + 1
            if pusu_bilgi["durum"] == "PUSU_BEKLIYOR":
                kalan_yuzde = round(((fiyat - pusu_bilgi["hedef_alis"]) / pusu_bilgi["giris_fiyat"]) * 100, 2)
                alt_durum_html += (
                    f'<div class="pill-pusu">🎯 PUSUDA (Tur {tur_no}/{MAX_GUNLUK_TUR}): Giriş {pusu_bilgi["giris_fiyat"]:.2f} ₺ '
                    f'➡️ Alım Hedefi (-%{PUSU_DUSUS_ORANI}): <b>{pusu_bilgi["hedef_alis"]:.2f} ₺</b> (Kalan: %{max(0.0, kalan_yuzde):.2f})</div>'
                )
            elif pusu_bilgi["durum"] == "ALINDI_HEDEF_BEKLIYOR":
                alt_durum_html += (
                    f'<div class="pill-pusu" style="border-color:#10b981; color:#34d399; background:rgba(16,185,129,0.14);">'
                    f'✅ ALIM SİNYALİ VERİLDİ ({pusu_bilgi["alis_fiyat"]:.2f} ₺) ➡️ Hasat Hedefi (+%{KAR_AL_ORANI}): <b>{pusu_bilgi["kar_hedef"]:.2f} ₺</b></div>'
                )

        dk_bilgi = hafiza["devre_kesiciler"].get(hisse)
        if dk_bilgi:
            kalan_sn = max(0, int(900 - (datetime.now(TR_SAAT).timestamp() - dk_bilgi["baslangic_ts"])))
            dk_dakika = kalan_sn // 60
            dk_saniye = kalan_sn % 60
            alt_durum_html += (
                f'<div class="pill-devre">{dk_bilgi["yon"]} • ⏳ Açılışa Kalan: <b>{dk_dakika:02d}:{dk_saniye:02d}</b></div>'
            )

        st.markdown(f"""
        <div class="swipe-container">
          <div class="swipe-main">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}{u_eki}" target="_self" style="display:flex; align-items:center; gap:10px; text-decoration:none; overflow:hidden; flex:1;">
                {logo_html}
                <div style="overflow:hidden;">
                  <div style="display:flex; align-items:center; gap:6px;">
                    <span style="font-size:15px; font-weight:800; color:#f8fafc;">{hisse}</span>
                    <span style="font-size:10.5px; color:#38bdf8; background:#122442; padding:1px 5px; border-radius:4px; font-weight:700;">{rel_hacim:.1f}X</span>
                  </div>
                  <div style="font-size:11px; color:#64748b; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:170px;">{sirket_adi}</div>
                </div>
              </a>
              <div style="text-align:right; flex-shrink:0; margin-left:8px;">
                <div style="display:flex; align-items:center; justify-content:flex-end; gap:6px;">
                  <span style="font-size:15px; font-weight:800; color:#f8fafc;">{fiyat:,.2f} ₺</span>
                  <span class="{badge_cls}">{arti}{degisim:.2f}%</span>
                </div>
                <div style="font-size:10.5px; color:#64748b; margin-top:2px;">Canlı: {saat_etiketi}</div>
              </div>
            </div>
            {ekstra_rozetler}
            {alt_durum_html}
          </div>
          <div class="swipe-actions">
            {aksiyon_butonlari}
          </div>
        </div>
        """, unsafe_allow_html=True)

    if secilen_sayfa == "📊 Analiz Detay" and st.session_state.get("secili_veri"):
        sd = ws_canli_fiyat_uygula(st.session_state.secili_veri)
        s_hisse = str(sd[0]).strip().upper()
        s_fiyat = float(sd[1] or 0.0)
        s_deg = float(sd[2] or 0.0)
        s_rel = float(sd[3] or 0.0)
        s_yuk = float(sd[4] or s_fiyat)
        s_dus = float(sd[5] or s_fiyat)
        s_lot = float(sd[6] or 0.0)
        s_cmf = float(sd[7] or 0.0)
        s_mfi = int(round(float(sd[8] or 0)))
        s_rsi = int(round(float(sd[9] or 0)))
        s_vwap = float(sd[10] or s_fiyat)
        s_hacim = float(sd[11]) if len(sd) > 11 and sd[11] is not None else (s_lot * s_fiyat)
        s_stop = round(s_vwap * 0.99, 2)
        s_aralik = s_yuk - s_dus
        s_alici = max(0, min(100, int(round(((s_fiyat - s_dus) / s_aralik) * 100)))) if s_aralik > 0 else 100
        s_satici = 100 - s_alici
        ai_puan, ai_karar, ai_yorum, h1, h2 = kapsamli_ai_analizi_uret(
            s_fiyat, s_deg, s_rel, s_cmf, s_mfi, s_rsi, s_vwap, s_stop, s_alici, eslesme_sayaci.get(s_hisse, 1)
        )

        brut_uyari_kutu = '<div class="pill-brut" style="margin-bottom:8px;">🚫 İKAZ: BU HİSSE BRÜT TAKAS KAPSAMINDADIR (Aynı Gün Satılamaz)</div>' if s_hisse in brut_set else ""

        st.markdown(f"""
        <div class="ai-panel">
          {brut_uyari_kutu}
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <span style="font-weight:800; color:#38bdf8; font-size:17px;">🤖 #{s_hisse} • {s_fiyat:,.2f} ₺</span>
            <span style="background:#064e3b; color:#34d399; padding:3px 10px; border-radius:7px; font-weight:800;">AI SKOR: {ai_puan}/100</span>
          </div>
          <div style="font-size:13px; font-weight:800; color:#f8fafc; margin-bottom:6px;">{ai_karar}</div>
          <div class="ai-grid">
            <div class="ai-metric">
              <div style="font-size:10.5px; color:#94a3b8;">⚖️ ALICI / SATICI BASKISI</div>
              <div style="font-size:13px; font-weight:800; color:#34d399;">%{s_alici} Alıcı <span style="color:#64748b;">/</span> <span style="color:#f87171;">%{s_satici} Satıcı</span></div>
            </div>
            <div class="ai-metric">
              <div style="font-size:10.5px; color:#94a3b8;">🧭 TAHTACI MALİYETİ (VWAP)</div>
              <div style="font-size:13px; font-weight:800; color:#38bdf8;">{s_vwap:.2f} ₺</div>
            </div>
            <div class="ai-metric">
              <div style="font-size:10.5px; color:#94a3b8;">🛑 KESİN STOP SEVİYESİ</div>
              <div style="font-size:13px; font-weight:800; color:#f87171;">{s_stop:.2f} ₺</div>
            </div>
            <div class="ai-metric">
              <div style="font-size:10.5px; color:#94a3b8;">🎯 1. & 2. HEDEF BÖLGESİ</div>
              <div style="font-size:13px; font-weight:800; color:#fbbf24;">{h1:.2f} ₺ • {h2:.2f} ₺</div>
            </div>
          </div>
          <div style="font-size:12px; color:#94a3b8; margin-bottom:6px;">
            💰 Hacim: <b style="color:#34d399;">{tam_tl_formatla(s_hacim)}</b> ({s_rel:.2f}X) &nbsp;|&nbsp; RSI: <b>{s_rsi}</b> &nbsp;|&nbsp; MFI: <b>{s_mfi}</b> &nbsp;|&nbsp; CMF: <b>{s_cmf:+.2f}</b>
          </div>
          <div style="font-size:13px; color:#e2e8f0; line-height:1.45;">{ai_yorum}</div>
        </div>
        """, unsafe_allow_html=True)

        ab1, ab2 = st.columns(2)
        with ab1:
            if st.button(f"⭐ #{s_hisse} Favorilere Ekle", use_container_width=True):
                if s_hisse not in hafiza["favoriler"]:
                    hafiza["favoriler"].append(s_hisse)
                    kalici_hafiza_kaydet(hafiza)
                    url_durumunu_senkronize_et()
                    st.toast(f"⭐ #{s_hisse} Favorilere eklendi!")
        with ab2:
            if st.button(f"🔔 {h1:.2f} ₺ Hedef Alarmı Kur", use_container_width=True):
                hafiza["alarmlar"][s_hisse] = h1
                kalici_hafiza_kaydet(hafiza)
                st.toast(f"🔔 #{s_hisse} için {h1:.2f} ₺ alarmı kuruldu!")

        zaman_sec = st.radio(
            "Grafik Zaman Dilimi:",
            ["15 Dakika", "1 Saat", "Günlük"],
            index=2,
            horizontal=True,
            label_visibility="collapsed",
        )
        fig = sade_vwma_mum_grafigi_ciz(s_hisse, zaman_sec, s_fiyat)
        if fig:
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "scrollZoom": True})

        with st.expander("📊 Tahta Derinliği & Destek/Direnç Kademeleri", expanded=False):
            adim = round(max(0.02, s_fiyat * 0.002), 2)
            st.markdown(f"""
            <div class="derinlik-kutu">
              <div style="display:flex; justify-content:space-between; font-weight:800; margin-bottom:6px;">
                <span style="color:#34d399;">🟢 ALIŞ KADEMELERİ (Destek)</span>
                <span style="color:#f87171;">🔴 SATIŞ KADEMELERİ (Direnç)</span>
              </div>
              <div style="display:flex; justify-content:space-between; padding:3px 0; border-bottom:1px solid #16243d;">
                <span style="color:#34d399;"><b>{s_fiyat - adim:,.2f} ₺</b> (1. Destek)</span>
                <span style="color:#f87171;"><b>{s_fiyat + adim:,.2f} ₺</b> (1. Direnç)</span>
              </div>
              <div style="display:flex; justify-content:space-between; padding:3px 0; border-bottom:1px solid #16243d;">
                <span style="color:#34d399;"><b>{s_fiyat - adim*2:,.2f} ₺</b> (2. Destek)</span>
                <span style="color:#f87171;"><b>{s_fiyat + adim*2:,.2f} ₺</b> (2. Direnç)</span>
              </div>
              <div style="display:flex; justify-content:space-between; padding:3px 0;">
                <span style="color:#38bdf8;">🧭 Tahtacı Maliyeti: <b>{s_vwap:,.2f} ₺</b></span>
                <span style="color:#fbbf24;">🛑 Kesin Stop: <b>{s_stop:,.2f} ₺</b></span>
              </div>
            </div>
            """, unsafe_allow_html=True)

    elif secilen_sayfa == "🏠 Anasayfa":
        if hafiza["pusu_kayitlari"]:
            p_col1, p_col2 = st.columns([3, 1])
            with p_col1:
                st.markdown(f'<div style="font-size:14px; font-weight:800; color:#38bdf8; margin:4px 2px;">🎯 Aktif Pusu & Tarama Sinyalleri ({len(hafiza["pusu_kayitlari"])})</div>', unsafe_allow_html=True)
            with p_col2:
                if st.button("🗑️ Tümünü Sil", key="temizle_pusu_btn", use_container_width=True):
                    for k_hisse in list(hafiza["pusu_kayitlari"].keys()):
                        if k_hisse not in hafiza["silinen_hisseler"]:
                            hafiza["silinen_hisseler"].append(k_hisse)
                    hafiza["pusu_kayitlari"] = {}
                    kalici_hafiza_kaydet(hafiza)
                    url_durumunu_senkronize_et()
                    st.toast("🗑️ Tüm pusu listesi kalıcı olarak temizlendi!")
                    st.rerun()

            for p_hisse in list(hafiza["pusu_kayitlari"].keys()):
                if p_hisse not in hafiza["silinen_hisseler"]:
                    p_veri = tek_hisse_sorgula(p_hisse)
                    if p_veri:
                        sola_kaydirmali_hisse_satiri_ciz(p_veri, kart_modu="tarama")

        f_col1, f_col2 = st.columns([3, 1])
        with f_col1:
            st.markdown(f'<div style="font-size:15px; font-weight:800; color:#f8fafc; margin:6px 2px;">⭐ Favorites <span style="color:#38bdf8; font-size:12px;">({len(takip_verileri)})</span></div>', unsafe_allow_html=True)
        with f_col2:
            if hafiza["favoriler"] and st.button("🗑️ Listeyi Sil", key="temizle_fav_btn", use_container_width=True):
                hafiza["favoriler"] = []
                kalici_hafiza_kaydet(hafiza)
                url_durumunu_senkronize_et()
                st.toast("🗑️ Favori listesi tamamen temizlendi!")
                st.rerun()

        if not takip_verileri:
            st.info("Favori listeniz boş. Sağ üstteki 🔍 ikonuna basarak veya taramalardan hisse ekleyebilirsiniz.")
        for d in takip_verileri:
            sola_kaydirmali_hisse_satiri_ciz(d, kart_modu="favori")

        haber_sekme = st.radio("Haber Türü:", ["Piyasa Haberleri", "Hisse Haberleri"], horizontal=True, label_visibility="collapsed")
        p_haber, h_haber = canli_haberler_getir()
        for h in (p_haber if haber_sekme == "Piyasa Haberleri" else h_haber)[:6]:
            st.markdown(f"""
            <div class="news-row">
              <div style="display:flex; justify-content:space-between; gap:8px;">
                <a href="{h['link']}" target="_blank" style="font-weight:700; font-size:13px; color:#e2e8f0; text-decoration:none;">{h['baslik']}</a>
                <span style="font-size:11px; color:#64748b; flex-shrink:0;">{h['saat']}</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

    elif secilen_sayfa == "🐋 Stratejiler":
        secilen_tarama = st.radio("Tarama Seçin:", list(STRATEJILER.keys()), horizontal=True, label_visibility="collapsed")
        liste = [d for d in tum_veriler.get(secilen_tarama, []) if str(d[0]).strip().upper() not in hafiza["silinen_hisseler"]]
        st.markdown(f'<div style="display:flex; justify-content:space-between; margin:6px 2px;"><span style="font-size:14px; font-weight:800; color:#38bdf8;">{secilen_tarama} ({len(liste)})</span><span style="font-size:11px; color:#64748b;">👈 Silmek için sola kaydırın</span></div>', unsafe_allow_html=True)
        if not liste:
            st.info("Bu taramada şu an gösterilecek hisse bulunmuyor.")
        for d in liste:
            sola_kaydirmali_hisse_satiri_ciz(d, kart_modu="tarama")

    elif secilen_sayfa == "🏆 Liderler 30":
        yukselenler, dusenler, hacimliler = piyasa_liderlerini_getir()
        l_sekme = st.radio("Liderler:", ["🚀 En Çok Yükselen 30", "🔻 En Çok Düşen 30", "💰 En Çok Hacimli 30"], horizontal=True, label_visibility="collapsed")
        hedef_l = yukselenler if "Yükselen" in l_sekme else (dusenler if "Düşen" in l_sekme else hacimliler)
        for d in hedef_l:
            sola_kaydirmali_hisse_satiri_ciz(d, kart_modu="tarama")

    elif secilen_sayfa == "🔔 Taramalarım":
        st.markdown('<div style="font-size:15px; font-weight:800; color:#38bdf8; margin:4px 0 8px 2px;">📡 Canlı Pusu, Devre Kesici & Alarmlar</div>', unsafe_allow_html=True)
        if hafiza["alarmlar"]:
            st.caption("🔔 Kurulu Manuel Fiyat Alarmlarım")
            alarm_verileri = coklu_hisse_sorgula(list(hafiza["alarmlar"].keys()))
            for d in alarm_verileri:
                hk = str(d[0]).strip().upper()
                gf = float(d[1] or 0.0)
                hf = hafiza["alarmlar"].get(hk, gf)
                durum = "🚨 HEDEF ULAŞILDI!" if gf >= hf else f"⏳ Hedef: {hf:.2f} ₺"
                st.markdown(f'<div class="swipe-container"><div class="swipe-main" style="display:flex; justify-content:space-between;"><b>#{hk} • {gf:.2f} ₺</b><span style="color:#38bdf8; font-weight:800;">{durum}</span></div></div>', unsafe_allow_html=True)
                if st.button(f"🗑️ #{hk} Alarmını Sil", key=f"del_al_{hk}"):
                    hafiza["alarmlar"].pop(hk, None)
                    kalici_hafiza_kaydet(hafiza)
                    st.rerun()

        st.caption("🚨 Özel Stratejilerden Düşen Hisseler & Pusu Durumu")
        birlesik_sinyaller = []
        eklenenler = set()
        for s_adi, s_liste in tum_veriler.items():
            for d in s_liste:
                hk = str(d[0]).strip().upper()
                if hk not in eklenenler and hk not in hafiza["silinen_hisseler"]:
                    eklenenler.add(hk)
                    birlesik_sinyaller.append(d)
        if not birlesik_sinyaller:
            st.info("Şu an özel taramalardan düşen aktif sinyal bulunmuyor.")
        for d in birlesik_sinyaller:
            sola_kaydirmali_hisse_satiri_ciz(d, kart_modu="tarama")

canli_terminal_govdesi()
