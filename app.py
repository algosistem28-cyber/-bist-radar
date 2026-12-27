from datetime import datetime
import xml.etree.ElementTree as ET
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
from ayarlar import STRATEJILER, TR_SAAT

st.set_page_config(
    page_title="BIST AI Terminal",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
header[data-testid="stHeader"],
footer,
#MainMenu,
[data-testid="stToolbar"],
[data-testid="stDecoration"],
[data-testid="stStatusWidget"],
[data-testid="manage-app-button"],
.stDeployButton,
iframe[title*="badge"],
iframe[src*="badge"],
div[class*="viewerBadge"],
div[class*="StatusWidget"],
a[href*="streamlit.io"] {
    display: none !important;
    visibility: hidden !important;
    height: 0px !important;
    width: 0px !important;
    opacity: 0 !important;
}

html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], section.main {
    background-color: #060b16 !important;
    background: radial-gradient(circle at top, #0c1930 0%, #060b16 65%, #040811 100%) !important;
    color: #e2e8f0 !important;
    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif !important;
}
.block-container {
    padding-top: 0.35rem !important;
    padding-bottom: 1rem !important;
    max-width: 980px !important;
    margin: 0 auto !important;
}

.stButton > button, .stLinkButton > a {
    background: #0f1c33 !important;
    color: #e2e8f0 !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 12.5px !important;
    padding: 0.34rem 0.6rem !important;
}
.stButton > button:hover, .stLinkButton > a:hover {
    background: #162b4d !important;
    border-color: #38bdf8 !important;
    color: #ffffff !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #0284c7 0%, #2563eb 100%) !important;
    border: none !important;
    color: #ffffff !important;
}

div[data-baseweb="select"] > div {
    background-color: #0d172a !important;
    color: #f8fafc !important;
    border: 1px solid #1e3a5f !important;
    border-radius: 12px !important;
}
div[data-baseweb="select"] span, div[data-baseweb="select"] input {
    color: #f8fafc !important;
}
ul[role="listbox"] {
    background-color: #0b1426 !important;
    border: 1px solid #1e3a5f !important;
}
ul[role="listbox"] li {
    color: #e2e8f0 !important;
}
ul[role="listbox"] li:hover {
    background-color: #162b4d !important;
}

div[role="radiogroup"] {
    background-color: #0b1324 !important;
    padding: 6px 10px !important;
    border-radius: 12px !important;
    border: 1px solid #172542 !important;
}
div[role="radiogroup"] label {
    color: #cbd5e1 !important;
    font-weight: 700 !important;
    font-size: 13px !important;
}

.swipe-container {
    display: flex;
    overflow-x: auto;
    scroll-snap-type: x mandatory;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: none;
    background: #0e182d;
    border: 1px solid #182947;
    border-radius: 12px;
    margin-bottom: 7px;
}
.swipe-container::-webkit-scrollbar { display: none; }
.swipe-main {
    min-width: 100%;
    scroll-snap-align: start;
    padding: 10px 12px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    box-sizing: border-box;
}
.swipe-actions {
    scroll-snap-align: end;
    display: flex;
    align-items: stretch;
    flex-shrink: 0;
}
.sw-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 0 14px;
    text-decoration: none !important;
    font-size: 11px;
    font-weight: 800;
    color: #ffffff !important;
    gap: 2px;
    min-width: 62px;
}
.sw-analiz { background: #0284c7; }
.sw-alarm { background: #d97706; }
.sw-fav { background: #059669; }
.sw-del { background: #dc2626; }

.ticker-alert-bar {
    background: linear-gradient(90deg, #0b192e 0%, #102a45 50%, #0b192e 100%);
    border: 1px solid #0284c7;
    border-radius: 10px;
    padding: 5px 10px;
    margin-bottom: 7px;
    font-size: 12px;
    font-weight: 700;
    color: #e0f2fe;
}
.endeks-box {
    background: #0b1426;
    border: 1px solid #1e3a5f;
    border-radius: 12px;
    padding: 9px 13px;
    margin-bottom: 6px;
}
.vt-logo {
    width: 36px;
    height: 36px;
    border-radius: 50%;
    object-fit: cover;
    background: #162542;
    border: 1px solid #263f6b;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 12px;
    color: #38bdf8;
    flex-shrink: 0;
}
.badge-up {
    background: rgba(16, 185, 129, 0.16);
    color: #34d399;
    border: 1px solid rgba(16, 185, 129, 0.35);
    padding: 2px 7px;
    border-radius: 6px;
    font-weight: 800;
    font-size: 11.5px;
}
.badge-down {
    background: rgba(239, 68, 68, 0.16);
    color: #f87171;
    border: 1px solid rgba(239, 68, 68, 0.35);
    padding: 2px 7px;
    border-radius: 6px;
    font-weight: 800;
    font-size: 11.5px;
}
.ai-panel {
    background: linear-gradient(145deg, #0b1528 0%, #0f203d 100%);
    border: 1px solid #2563eb;
    border-left: 4px solid #38bdf8;
    border-radius: 12px;
    padding: 14px;
    margin: 6px 0 10px 0;
}
.ai-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 7px;
    margin: 10px 0;
}
.ai-metric {
    background: #081020;
    border: 1px solid #172a4a;
    border-radius: 8px;
    padding: 7px 10px;
}
.news-row {
    background: #0d1629;
    border-bottom: 1px solid #16243d;
    padding: 9px 10px;
    border-radius: 8px;
    margin-bottom: 6px;
}
</style>
""", unsafe_allow_html=True)
TV_SCAN_URL = "".join(["https://", "scanner.", "tradingview.", "com/turkey/scan"])
TV_GLOBAL_URL = "".join(["https://", "scanner.", "tradingview.", "com/global/scan"])
TV_LOGO_BASE = "".join(["https://", "s3-symbol-logo.tradingview.", "com/"])
RADYO7_HTTPS_MP3 = "".join(["https://", "str.radyotvonline.", "net/radyo7"])
RADYO7_HTTPS_HLS = "".join(["https://", "moondigitaledge.radyotvonline.", "net/radyo7/playlist.m3u8"])
HLS_CDN_JS = "".join(["https://", "cdn.jsdelivr.", "net/npm/hls.js@latest"])
APP_FULL_URL = "".join(["https://", "balina.streamlit.", "app"])
TV_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

def tam_tl_formatla(tl_deger):
    if tl_deger is None or tl_deger <= 0:
        return "0 ₺"
    return f"{tl_deger:,.0f}".replace(",", ".") + " ₺"

def milyar_tl_formatla(tl_deger):
    if tl_deger is None or tl_deger <= 0:
        return "Veri Bekleniyor"
    if tl_deger >= 1_000_000_000:
        return f"{tl_deger / 1_000_000_000:.2f} Milyar ₺"
    elif tl_deger >= 1_000_000:
        return f"{tl_deger / 1_000_000:.1f} Milyon ₺"
    return tam_tl_formatla(tl_deger)

def logo_html_uret(sembol, logoid=None):
    if logoid and str(logoid).strip() and str(logoid) != "None":
        img_url = f"{TV_LOGO_BASE}{logoid}--big.svg"
        return f'<img src="{img_url}" class="vt-logo" onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';"><div class="vt-logo" style="display:none;">{sembol[:3]}</div>'
    return f'<div class="vt-logo">{sembol[:3]}</div>'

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

@st.cache_data(ttl=300)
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

@st.cache_data(ttl=45)
def endeks_ve_kur_getir():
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
            timeout=10,
        )
        if r_h.status_code == 200:
            vals = [float(x["d"][0] or 0.0) for x in r_h.json().get("data", []) if x.get("d")]
            toplam_bist_tl = sum(vals)
            ilk30_tl = sum(vals[:30])
            ilk50_tl = sum(vals[:50])
    except Exception:
        pass

    veriler = {}
    try:
        r = requests.post(
            TV_SCAN_URL,
            json={"symbols": {"tickers": ["BIST:XU100", "BIST:XU030", "BIST:XU050", "BIST:XU030D1!"], "query": {"types": []}}, "columns": ["name", "close", "change", "volume"]},
            headers=TV_HEADERS,
            timeout=10,
        )
        if r.status_code == 200:
            for item in r.json().get("data", []):
                s = item.get("s", "")
                d = item.get("d", [])
                if len(d) >= 4 and d[1] is not None:
                    f_val = float(d[1])
                    k_val = float(d[3] or 0.0)
                    if "XU100" in s:
                        h_str = milyar_tl_formatla(toplam_bist_tl)
                    elif "XU030D1!" in s:
                        h_str = milyar_tl_formatla(k_val * f_val * 10) if k_val > 0 else milyar_tl_formatla(ilk30_tl)
                    elif "XU030" in s:
                        h_str = milyar_tl_formatla(ilk30_tl)
                    else:
                        h_str = milyar_tl_formatla(ilk50_tl)
                    veriler[s] = {"fiyat": f_val, "degisim": float(d[2] or 0.0), "hacim": h_str}
    except Exception:
        pass

    try:
        r2 = requests.post(
            TV_GLOBAL_URL,
            json={"symbols": {"tickers": ["FX:USDTRY"], "query": {"types": []}}, "columns": ["name", "close", "change"]},
            headers=TV_HEADERS,
            timeout=10,
        )
        if r2.status_code == 200:
            for item in r2.json().get("data", []):
                d = item.get("d", [])
                if len(d) >= 3 and d[1] is not None:
                    veriler["FX:USDTRY"] = {"fiyat": float(d[1]), "degisim": float(d[2] or 0.0), "hacim": "Serbest Piyasa"}
    except Exception:
        pass

    return veriler

KOLON_LISTESI = [
    "name", "close", "change", "relative_volume_10d_calc",
    "high", "low", "volume", "ChaikinMoneyFlow",
    "MoneyFlow", "RSI", "VWAP", "Value.Traded", "description", "logoid"
]

@st.cache_data(ttl=45)
def tek_hisse_sorgula(sembol):
    temiz = sembol.strip().upper().replace("#", "")
    try:
        r = requests.post(
            TV_SCAN_URL,
            json={"symbols": {"tickers": [f"BIST:{temiz}"], "query": {"types": []}}, "columns": KOLON_LISTESI},
            headers=TV_HEADERS,
            timeout=10,
        )
        if r.status_code == 200:
            data = r.json().get("data", [])
            if data and len(data[0].get("d", [])) >= 14:
                return data[0]["d"]
    except Exception:
        pass
    return None

@st.cache_data(ttl=45)
def coklu_hisse_sorgula(sembol_listesi):
    if not sembol_listesi:
        return []
    tickers = [f"BIST:{s.strip().upper()}" for s in sembol_listesi]
    try:
        r = requests.post(
            TV_SCAN_URL,
            json={"symbols": {"tickers": tickers, "query": {"types": []}}, "columns": KOLON_LISTESI},
            headers=TV_HEADERS,
            timeout=10,
        )
        if r.status_code == 200:
            return [item["d"] for item in r.json().get("data", []) if len(item.get("d", [])) >= 14]
    except Exception:
        pass
    return []
@st.cache_data(ttl=60)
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
            r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, timeout=12)
            if r.status_code == 200:
                return [item["d"] for item in r.json().get("data", []) if len(item.get("d", [])) >= 14]
        except Exception:
            pass
        return []
    return liste_cek("change", "desc"), liste_cek("change", "asc"), liste_cek("Value.Traded", "desc")

@st.cache_data(ttl=45)
def canli_tarama_yap():
    tum_veriler, eslesme_sayaci = {}, {}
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
            r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, timeout=15)
            if r.status_code != 200:
                tum_veriler[strateji_adi] = []
                continue
            onayli_liste = []
            for item in r.json().get("data", []):
                d = item.get("d", [])
                if len(d) < 14 or d[0] is None or d[1] is None:
                    continue
                hisse = str(d[0]).strip().upper()
                fiyat = float(d[1])
                if "1. BALİNA TAKİBİ" in strateji_adi:
                    if not bb50_yukari_kesiyor_mu(hisse, fiyat):
                        continue
                onayli_liste.append(d)
                eslesme_sayaci[hisse] = eslesme_sayaci.get(hisse, 0) + 1
            tum_veriler[strateji_adi] = onayli_liste
        except Exception:
            tum_veriler[strateji_adi] = []
    return tum_veriler, eslesme_sayaci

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

@st.cache_data(ttl=120)
def hisse_mum_grafigi_ciz(sembol, periyot="3mo"):
    try:
        df = yf.download(f"{sembol}.IS", period=periyot, interval="1d", progress=False)
        if df.empty:
            return None
        if hasattr(df.columns, "levels"):
            df.columns = [c[0] for c in df.columns]
        df = df.dropna(subset=["Close"])
        df["SMA20"] = df["Close"].rolling(20).mean()
        df["BB_UP"] = df["SMA20"] + 2 * df["Close"].rolling(20).std()
        df["BB_LOW"] = df["SMA20"] - 2 * df["Close"].rolling(20).std()

        fig = go.Figure()
        fig.add_trace(go.Candlestick(
            x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
            name=sembol, increasing_line_color="#10b981", decreasing_line_color="#ef4444",
        ))
        fig.add_trace(go.Scatter(x=df.index, y=df["SMA20"], line=dict(color="#38bdf8", width=1.5), name="20G Ort."))
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_UP"], line=dict(color="rgba(148,163,184,0.45)", width=1, dash="dot"), name="BB Üst"))
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_LOW"], line=dict(color="rgba(148,163,184,0.45)", width=1, dash="dot"), name="BB Alt"))

        fig.update_layout(
            title=f"📈 #{sembol} Canlı Mum Grafiği & Bollinger Bantları",
            template="plotly_dark",
            paper_bgcolor="#081021",
            plot_bgcolor="#0c162b",
            height=360,
            margin=dict(l=8, r=8, t=38, b=8),
            xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        )
        return fig
    except Exception:
        return None
qp = st.query_params
if "takip_listesi" not in st.session_state:
    if "favs" in qp and qp["favs"]:
        st.session_state.takip_listesi = [x.strip().upper() for x in qp["favs"].split(",") if x.strip()]
    else:
        st.session_state.takip_listesi = ["ORZAX", "ISSEN", "DEVA"]

if "alarmlar" not in st.session_state:
    st.session_state.alarmlar = {}
if "islenen_komut_id" not in st.session_state:
    st.session_state.islenen_komut_id = ""
if "aktif_sayfa" not in st.session_state:
    st.session_state.aktif_sayfa = "🏠 Anasayfa"

def favs_param_str():
    return ",".join(st.session_state.takip_listesi)

if "sw_act" in qp and "sw_sym" in qp:
    komut_id = f"{qp.get('sw_act')}_{qp.get('sw_sym')}_{qp.get('sw_ts', '')}"
    if komut_id != st.session_state.islenen_komut_id:
        st.session_state.islenen_komut_id = komut_id
        act = str(qp["sw_act"]).strip().lower()
        sym = str(qp["sw_sym"]).strip().upper()
        bulunan_sw = tek_hisse_sorgula(sym)
        if act == "analiz" and bulunan_sw:
            st.session_state.secili_veri = bulunan_sw
            st.session_state.aktif_sayfa = "📊 Analiz Detay"
        elif act == "alarm" and bulunan_sw:
            f_val = float(bulunan_sw[1] or 0.0)
            st.session_state.alarmlar[sym] = round(f_val * 1.03, 2)
            st.toast(f"🔔 #{sym} için {round(f_val * 1.03, 2)} ₺ hedef alarmı kuruldu!")
        elif act == "ekle":
            if sym not in st.session_state.takip_listesi:
                st.session_state.takip_listesi.append(sym)
                st.toast(f"⭐ #{sym} Favorilere eklendi!")
        elif act == "cikar":
            st.session_state.takip_listesi = [x for x in st.session_state.takip_listesi if x != sym]
            st.toast(f"🗑️ #{sym} listeden silindi!")
    st.query_params.clear()
    if st.session_state.takip_listesi:
        st.query_params["favs"] = favs_param_str()

components.html(f"""
<div style="background:linear-gradient(90deg, #081224 0%, #0d1f3d 100%); border:1px solid #1e3a5f; border-radius:12px; padding:7px 11px; display:flex; justify-content:space-between; align-items:center; font-family:sans-serif; color:#f8fafc; gap:6px;">
  <div style="display:flex; align-items:center; gap:6px;">
    <span style="font-size:13.5px; font-weight:900; color:#38bdf8;">⚡ BIST</span>
    <span id="led_clock" style="font-family:'Courier New', monospace; font-size:15px; font-weight:900; color:#34d399; background:#040811; padding:3px 7px; border-radius:6px; border:1px solid #10b981;">00:00:00</span>
  </div>
  <div style="display:flex; align-items:center; gap:5px; flex-shrink:0;">
    <button id="r7_btn" onclick="togglePersistentRadyo7()" style="background:#059669; color:#ffffff; border:none; border-radius:7px; padding:5px 10px; font-size:11.5px; font-weight:800; cursor:pointer;">📻 Radyo 7 ▶</button>
    <a href="{APP_FULL_URL}" target="_blank" title="Tarayıcıda Aç" style="background:#0284c7; color:#ffffff; text-decoration:none; border-radius:7px; padding:5px 8px; font-size:11.5px; font-weight:800;">📲</a>
    <a href="?sw_act=refresh&sw_sym=ALL&sw_ts={int(datetime.now().timestamp())}" target="_self" title="Yenile" style="background:#1e293b; color:#38bdf8; text-decoration:none; border:1px solid #334155; border-radius:7px; padding:4px 8px; font-size:12px; font-weight:800;">↻</a>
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
      btn.textContent = "⏳ Açılıyor...";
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
""", height=52)
if st.session_state.aktif_sayfa != "🏠 Anasayfa":
    if st.button("⬅️ Ana Ekrana Geri Dön", use_container_width=True, type="primary"):
        st.session_state.aktif_sayfa = "🏠 Anasayfa"
        st.rerun()

simdi_tr = datetime.now(TR_SAAT)
saat_etiketi = simdi_tr.strftime("%H:%M:%S")
endeksler = endeks_ve_kur_getir()
tum_veriler, eslesme_sayaci = canli_tarama_yap()
takip_verileri = coklu_hisse_sorgula(st.session_state.takip_listesi)

tarama_uyari_parcalari = []
gorulen_uyari = set()
for s_adi, s_liste in tum_veriler.items():
    for item in s_liste[:8]:
        hk = str(item[0]).strip().upper()
        if hk not in gorulen_uyari:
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

xu100 = endeksler.get("BIST:XU100", {"fiyat": 0.0, "degisim": 0.0, "hacim": "Veri Bekleniyor"})
xu100_renk = "#34d399" if xu100["degisim"] >= 0 else "#f87171"
xu100_arti = "+" if xu100["degisim"] > 0 else ""

st.markdown(f"""
<div class="endeks-box">
  <div style="display:flex; justify-content:space-between; align-items:center;">
    <div style="display:flex; align-items:center; gap:10px;">
      <div class="vt-logo" style="width:32px; height:32px; font-size:10px; background:#0f2942; border-color:#38bdf8;">BIST</div>
      <div>
        <div style="font-weight:800; font-size:14px; color:#f8fafc;">BIST 100</div>
        <div style="font-size:11px; color:#94a3b8;">💰 Hacim: <span style="color:#34d399; font-weight:800;">{xu100['hacim']}</span></div>
      </div>
    </div>
    <div style="text-align:right;">
      <span style="font-weight:800; font-size:15px; color:#f8fafc;">{xu100['fiyat']:,.1f}</span>
      <span class="badge-up" style="color:{xu100_renk}; margin-left:6px;">{xu100_arti}{xu100['degisim']:.2f}%</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

with st.expander("📊 Tüm Endeksleri Göster (BIST 30 • BIST 50 • VİOP 30 • Dolar)", expanded=False):
    for e_kod, e_ad, e_alt in [
        ("BIST:XU030", "BIST 30", "XU030 • Endeks Hacmi"),
        ("BIST:XU050", "BIST 50", "XU050 • Endeks Hacmi"),
        ("BIST:XU030D1!", "VİOP 30", "XU030D1! • Vadeli Hacim"),
        ("FX:USDTRY", "DOLAR / TL", "USDTRY • Serbest Piyasa"),
    ]:
        ev = endeksler.get(e_kod)
        if ev:
            er = "#34d399" if ev["degisim"] >= 0 else "#f87171"
            ea = "+" if ev["degisim"] > 0 else ""
            f_fmt = f"{ev['fiyat']:,.2f} ₺" if "FX" in e_kod else f"{ev['fiyat']:,.1f}"
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; padding:7px 4px; border-bottom:1px solid #16243d;">
              <div>
                <div style="font-weight:800; font-size:13px; color:#f8fafc;">{e_ad}</div>
                <div style="font-size:11px; color:#64748b;">{e_alt} • <span style="color:#38bdf8; font-weight:700;">{ev['hacim']}</span></div>
              </div>
              <div style="text-align:right;">
                <span style="font-weight:800; font-size:13.5px; color:#f8fafc;">{f_fmt}</span>
                <span style="font-size:11.5px; font-weight:800; color:{er}; margin-left:6px;">{ea}{ev['degisim']:.2f}%</span>
              </div>
            </div>
            """, unsafe_allow_html=True)

tum_hisseler = tum_bist_hisse_listesi_getir()
secilen_arama = st.selectbox(
    "Akıllı Hisse Ara:",
    options=["🔍 Hisse yazın veya listeden seçin (Örn: THYAO, ORZAX)..."] + tum_hisseler,
    index=0,
    label_visibility="collapsed",
)

if secilen_arama and not secilen_arama.startswith("🔍 Hisse yazın"):
    secilen_kod = secilen_arama.split("—")[0].strip().upper()
    if st.session_state.get("son_aranan_kod") != secilen_kod:
        st.session_state.son_aranan_kod = secilen_kod
        bulunan = tek_hisse_sorgula(secilen_kod)
        if bulunan:
            st.session_state.secili_veri = bulunan
            st.session_state.aktif_sayfa = "📊 Analiz Detay"
            st.rerun()
else:
    st.session_state.son_aranan_kod = ""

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

def sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False):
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
    f_param = f"&favs={favs_param_str()}" if st.session_state.takip_listesi else ""

    ucuncu_buton = (
        f'<a href="?sw_act=cikar&sw_sym={hisse}&sw_ts={ts_now}{f_param}" target="_self" class="sw-btn sw-del"><span>🗑️</span><span>Sil</span></a>'
        if silinebilir_favori
        else f'<a href="?sw_act=ekle&sw_sym={hisse}&sw_ts={ts_now}{f_param}" target="_self" class="sw-btn sw-fav"><span>⭐</span><span>Ekle</span></a>'
    )

    st.markdown(f"""
    <div class="swipe-container">
      <div class="swipe-main">
        <a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}{f_param}" target="_self" style="display:flex; align-items:center; gap:10px; text-decoration:none; overflow:hidden; flex:1;">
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
          <div style="font-size:11px; color:#94a3b8; margin-top:2px;">
            <span style="color:#34d399; font-weight:700;">{tam_tl_formatla(parasal_hacim)}</span> <span style="color:#475569;">|</span> {saat_etiketi}
          </div>
        </div>
      </div>
      <div class="swipe-actions">
        <a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}{f_param}" target="_self" class="sw-btn sw-analiz"><span>🤖</span><span>Analiz</span></a>
        <a href="?sw_act=alarm&sw_sym={hisse}&sw_ts={ts_now}{f_param}" target="_self" class="sw-btn sw-alarm"><span>🔔</span><span>Alarm</span></a>
        {ucuncu_buton}
      </div>
    </div>
    """, unsafe_allow_html=True)

if secilen_sayfa == "📊 Analiz Detay" and st.session_state.get("secili_veri"):
    sd = st.session_state.secili_veri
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

    st.markdown(f"""
    <div class="ai-panel">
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
            if s_hisse not in st.session_state.takip_listesi:
                st.session_state.takip_listesi.append(s_hisse)
                st.query_params["favs"] = favs_param_str()
                st.toast(f"⭐ #{s_hisse} Favorilere eklendi!")
    with ab2:
        if st.button(f"🔔 {h1:.2f} ₺ Hedef Alarmı Kur", use_container_width=True):
            st.session_state.alarmlar[s_hisse] = h1
            st.toast(f"🔔 #{s_hisse} için {h1:.2f} ₺ alarmı kuruldu!")

    g_periyot = st.radio("Periyot:", ["1mo", "3mo", "6mo", "1y"], index=1, horizontal=True, label_visibility="collapsed")
    fig = hisse_mum_grafigi_ciz(s_hisse, g_periyot)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

elif secilen_sayfa == "🏠 Anasayfa":
    st.markdown(f'<div style="display:flex; justify-content:space-between; align-items:center; margin:4px 2px 6px 2px;"><span style="font-size:15px; font-weight:800; color:#f8fafc;">⭐ Favorites <span style="color:#38bdf8; font-size:12px;">({len(takip_verileri)})</span></span><span style="font-size:11px; color:#64748b;">👈 Analiz / Sil için sola kaydırın</span></div>', unsafe_allow_html=True)
    if not takip_verileri:
        st.info("Favori listeniz boş. Yukarıdaki arama kutusundan veya taramalardan hisse ekleyebilirsiniz.")
    for d in takip_verileri:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=True)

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
    liste = tum_veriler.get(secilen_tarama, [])
    st.markdown(f'<div style="display:flex; justify-content:space-between; margin:6px 2px;"><span style="font-size:14px; font-weight:800; color:#38bdf8;">{secilen_tarama} ({len(liste)})</span><span style="font-size:11px; color:#64748b;">👈 Sola kaydırın</span></div>', unsafe_allow_html=True)
    if not liste:
        st.info("Bu taramada şu an kriterlere uyan hisse bulunmuyor.")
    for d in liste:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False)

elif secilen_sayfa == "🏆 Liderler 30":
    yukselenler, dusenler, hacimliler = piyasa_liderlerini_getir()
    l_sekme = st.radio("Liderler:", ["🚀 En Çok Yükselen 30", "🔻 En Çok Düşen 30", "💰 En Çok Hacimli 30"], horizontal=True, label_visibility="collapsed")
    hedef_l = yukselenler if "Yükselen" in l_sekme else (dusenler if "Düşen" in l_sekme else hacimliler)
    for d in hedef_l:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False)

elif secilen_sayfa == "🔔 Taramalarım":
    st.markdown('<div style="font-size:15px; font-weight:800; color:#38bdf8; margin:4px 0 8px 2px;">📡 Canlı Tarama Uyarıları & Alarmlar</div>', unsafe_allow_html=True)
    if st.session_state.alarmlar:
        st.caption("🔔 Kurulu Fiyat Alarmlarım")
        alarm_verileri = coklu_hisse_sorgula(list(st.session_state.alarmlar.keys()))
        for d in alarm_verileri:
            hk = str(d[0]).strip().upper()
            gf = float(d[1] or 0.0)
            hf = st.session_state.alarmlar.get(hk, gf)
            durum = "🚨 HEDEF ULAŞILDI!" if gf >= hf else f"⏳ Hedef: {hf:.2f} ₺"
            st.markdown(f'<div class="swipe-container"><div class="swipe-main"><b>#{hk} • {gf:.2f} ₺</b><span style="color:#38bdf8; font-weight:800;">{durum}</span></div></div>', unsafe_allow_html=True)
            if st.button(f"🗑️ #{hk} Alarmını Sil", key=f"del_al_{hk}"):
                st.session_state.alarmlar.pop(hk, None)
                st.rerun()

    st.caption("🚨 Özel Stratejilerden Düşen Son Hisseler")
    birlesik_sinyaller = []
    eklenenler = set()
    for s_adi, s_liste in tum_veriler.items():
        for d in s_liste:
            hk = str(d[0]).strip().upper()
            if hk not in eklenenler:
                eklenenler.add(hk)
                birlesik_sinyaller.append(d)
    if not birlesik_sinyaller:
        st.info("Şu an özel taramalardan düşen aktif sinyal bulunmuyor.")
    for d in birlesik_sinyaller:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False)
