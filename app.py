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
    padding-top: 0.45rem !important;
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
    padding: 0.32rem 0.55rem !important;
}
.stButton > button:hover, .stLinkButton > a:hover {
    background: #162b4d !important;
    border-color: #38bdf8 !important;
    color: #ffffff !important;
}

.stTextInput input, .stNumberInput input, div[data-baseweb="input"] {
    background-color: #0d172a !important;
    color: #f8fafc !important;
    border: 1px solid #1e3252 !important;
    border-radius: 12px !important;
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

/* SOLA KAYDIRMALI (SWIPE) HİSSE SATIRI CSS */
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
.swipe-container::-webkit-scrollbar {
    display: none;
}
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

.vt-pill-top {
    background: #0d172a;
    border: 1px solid #1e3252;
    border-radius: 999px;
    padding: 6px 14px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 10px;
    font-size: 12.5px;
}
.vt-section-box {
    background: #0a1222;
    border: 1px solid #16243d;
    border-radius: 14px;
    padding: 10px 12px;
    margin: 10px 0;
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
    background: linear-gradient(145deg, #0c172b 0%, #10203b 100%);
    border: 1px solid #2563eb;
    border-left: 4px solid #38bdf8;
    border-radius: 12px;
    padding: 13px;
    margin: 8px 0 12px 0;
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
            json={"symbols": {"tickers": ["BIST:XU100", "BIST:XU030", "BIST:XU050"], "query": {"types": []}}, "columns": ["name", "close", "change"]},
            headers=TV_HEADERS,
            timeout=10,
        )
        if r.status_code == 200:
            for item in r.json().get("data", []):
                s = item.get("s", "")
                d = item.get("d", [])
                if len(d) >= 3 and d[1] is not None:
                    h_val = toplam_bist_tl if "XU100" in s else (ilk30_tl if "XU030" in s else ilk50_tl)
                    veriler[s] = {"fiyat": float(d[1]), "degisim": float(d[2] or 0.0), "hacim": milyar_tl_formatla(h_val)}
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
                    veriler["FX:USDTRY"] = {"fiyat": float(d[1]), "degisim": float(d[2] or 0.0), "hacim": "Döviz Kuru"}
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

def yapay_zeka_analizi_uret(fiyat, degisim, rel_hacim, cmf, mfi, rsi, vwap, stop, alici_orani, onay_sayisi=1):
    puan = 50
    guclu, riskler = [], []
    if onay_sayisi >= 3:
        puan += 18
        guclu.append("3 tarama modülünden tam onay aldı")
    elif onay_sayisi == 2:
        puan += 10
        guclu.append("2 farklı tarama modülünün kesişiminde")
    if rel_hacim >= 2.5:
        puan += 12
        guclu.append(f"hacim ortalamasının {rel_hacim:.2f} katına çıktı")
    elif rel_hacim >= 1.5:
        puan += 7
        guclu.append(f"ortalamanın {rel_hacim:.2f} katı hacim artışı var")
    if cmf >= 0.15:
        puan += 8
        guclu.append("kurumsal para akışı güçlü pozitif")
    elif cmf < -0.05:
        puan -= 8
        riskler.append("para çıkışı gözleniyor")
    if alici_orani >= 80:
        puan += 8
        guclu.append(f"alıcı baskısı %{alici_orani} ile çok güçlü")
    elif alici_orani < 45:
        puan -= 10
        riskler.append(f"satış baskısı (%{alici_orani}) mevcut")
    if 52 <= rsi <= 70:
        puan += 6
        guclu.append(f"RSI ({rsi}) ideal yükseliş bölgesinde")
    elif rsi > 75:
        puan -= 7
        riskler.append(f"RSI ({rsi}) aşırı alım sınırında")
    if fiyat > vwap:
        puan += 5
        guclu.append(f"fiyat maliyetinin ({vwap:.2f} ₺) üzerinde")
    else:
        puan -= 7
        riskler.append(f"fiyat maliyetinin ({vwap:.2f} ₺) altında")

    puan = max(10, min(99, puan))
    durum = "🟢 ÇOK GÜÇLÜ İVME" if puan >= 80 else ("🟢 POZİTİF GÖRÜNÜM" if puan >= 65 else ("🟡 DİKKATLİ TAKİP" if puan >= 45 else "🔴 ZAYIF / SATIŞ BASKILI"))
    ozet = (", ".join(guclu).capitalize() + ".") if guclu else "Göstergeler dengeli seyrediyor."
    ek = (" ⚠️ Dikkat: " + "; ".join(riskler) + ".") if riskler else f" 🛡️ {vwap:.2f} ₺ maliyet üzerinde kalındıkça {stop:.2f} ₺ stop seviyesiyle pozitif yapı korunur."
    return puan, durum, ozet + ek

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
            height=380,
            margin=dict(l=8, r=8, t=38, b=8),
            xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        )
        return fig
    except Exception:
        return None

def hafizayi_yukle():
    qp = st.query_params
    if "takip_listesi" not in st.session_state:
        st.session_state.takip_listesi = [x.strip().upper() for x in qp["takip"].split(",") if x.strip()] if "takip" in qp and qp["takip"] else ["ISSEN", "DEVA", "ORZAX", "THYAO", "ASELS"]
    if "alarmlar" not in st.session_state:
        alarmlar_sozluk = {}
        if "alarm" in qp and qp["alarm"]:
            for parca in qp["alarm"].split(","):
                if ":" in parca:
                    k, v = parca.split(":", 1)
                    try:
                        alarmlar_sozluk[k.strip().upper()] = float(v)
                    except ValueError:
                        pass
        st.session_state.alarmlar = alarmlar_sozluk

def hafizayi_kaydet():
    if st.session_state.takip_listesi:
        st.query_params["takip"] = ",".join(st.session_state.takip_listesi)
    elif "takip" in st.query_params:
        del st.query_params["takip"]
    if st.session_state.alarmlar:
        st.query_params["alarm"] = ",".join([f"{k}:{v}" for k, v in st.session_state.alarmlar.items()])
    elif "alarm" in st.query_params:
        del st.query_params["alarm"]

hafizayi_yukle()

# SOLA KAYDIRMA (SWIPE) AKSİYONLARINI YAKALA
qp = st.query_params
if "sw_act" in qp and "sw_sym" in qp:
    act = str(qp["sw_act"]).strip().lower()
    sym = str(qp["sw_sym"]).strip().upper()
    del st.query_params["sw_act"]
    del st.query_params["sw_sym"]
    bulunan_sw = tek_hisse_sorgula(sym)
    if act == "analiz" and bulunan_sw:
        st.session_state.secili_veri = bulunan_sw
        st.session_state.analiz_acik = True
    elif act == "alarm" and bulunan_sw:
        f_val = float(bulunan_sw[1] or 0.0)
        st.session_state.alarmlar[sym] = round(f_val * 1.03, 2)
        hafizayi_kaydet()
        st.toast(f"🔔 #{sym} için {round(f_val * 1.03, 2)} ₺ hedef alarmı kuruldu!")
    elif act == "ekle":
        if sym not in st.session_state.takip_listesi:
            st.session_state.takip_listesi.append(sym)
            hafizayi_kaydet()
            st.toast(f"⭐ #{sym} Favorilere eklendi!")
    elif act == "cikar":
        if sym in st.session_state.takip_listesi:
            st.session_state.takip_listesi.remove(sym)
            hafizayi_kaydet()
            st.toast(f"🗑️ #{sym} listeden çıkarıldı!")

simdi_tr = datetime.now(TR_SAAT)
saat_etiketi = simdi_tr.strftime("%H:%M:%S")
endeksler = endeks_ve_kur_getir()
tum_veriler, eslesme_sayaci = canli_tarama_yap()
takip_verileri = coklu_hisse_sorgula(st.session_state.takip_listesi)

# 1. ÜST HAP ŞERİT
xu100 = endeksler.get("BIST:XU100", {"fiyat": 0.0, "degisim": 0.0})
usd = endeksler.get("FX:USDTRY", {"fiyat": 0.0, "degisim": 0.0})
xu_renk = "#34d399" if xu100["degisim"] >= 0 else "#f87171"
xu_arti = "+" if xu100["degisim"] > 0 else ""

st.markdown(f"""
<div class="vt-pill-top">
  <div style="display:flex; align-items:center; gap:8px;">
    <span style="color:#38bdf8; font-weight:800;">⚡ XU100</span>
    <span style="color:#f8fafc; font-weight:800;">{xu100['fiyat']:,.1f}</span>
    <span style="color:{xu_renk}; font-weight:800;">{xu_arti}{xu100['degisim']:.2f}%</span>
    <span style="color:#475569;">|</span>
    <span style="color:#94a3b8; font-weight:700;">💵 {usd['fiyat']:,.2f} ₺</span>
  </div>
  <div style="display:flex; align-items:center; gap:8px;">
    <span style="font-family:'Courier New', monospace; color:#38bdf8; font-weight:800;">{saat_etiketi}</span>
    <span style="background:rgba(16,185,129,0.18); color:#34d399; padding:2px 7px; border-radius:999px; font-size:11px; font-weight:800;">• 1sn</span>
  </div>
</div>
""", unsafe_allow_html=True)

# 2. ARAMA KUTUSU & ALARMLARIM / YENİLE BARI
ac1, ac2, ac3 = st.columns([3.2, 1.3, 0.8])
with ac1:
    aranan = st.text_input("Hisse ara...", placeholder="🔍 Hisse ara (Örn: THYAO, ORZAX, ISSEN)...", label_visibility="collapsed")
with ac2:
    if st.button(f"🔔 Alarmlarım ({len(st.session_state.alarmlar)})", use_container_width=True):
        st.session_state.aktif_sayfa = "🔔 Alarmlarım"
with ac3:
    if st.button("🔄", use_container_width=True, help="Canlı Verileri Yenile"):
        st.cache_data.clear()
        st.rerun()

if aranan.strip():
    bulunan = tek_hisse_sorgula(aranan)
    if bulunan:
        st.session_state.secili_veri = bulunan
        st.session_state.analiz_acik = True

# 3. GEZİNME SEKMELERİ
nav_secenekler = ["🏠 Anasayfa", "🐋 Taramalarım", "🏆 Liderler 30", "🔔 Alarmlarım"]
if "aktif_sayfa" not in st.session_state:
    st.session_state.aktif_sayfa = "🏠 Anasayfa"

secilen_sayfa = st.radio(
    "Menü:",
    nav_secenekler,
    index=nav_secenekler.index(st.session_state.aktif_sayfa) if st.session_state.aktif_sayfa in nav_secenekler else 0,
    horizontal=True,
    label_visibility="collapsed",
)
st.session_state.aktif_sayfa = secilen_sayfa

def sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False):
    """Altında büyük butonlar olmayan, sola kaydırınca sağdan Analiz / Alarm / Çıkar açılan temiz satır."""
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

    ucuncu_buton = (
        f'<a href="?sw_act=cikar&sw_sym={hisse}" target="_self" class="sw-btn sw-del"><span>🗑️</span><span>Çıkar</span></a>'
        if silinebilir_favori
        else f'<a href="?sw_act=ekle&sw_sym={hisse}" target="_self" class="sw-btn sw-fav"><span>⭐</span><span>Ekle</span></a>'
    )

    st.markdown(f"""
    <div class="swipe-container">
      <div class="swipe-main">
        <a href="?sw_act=analiz&sw_sym={hisse}" target="_self" style="display:flex; align-items:center; gap:10px; text-decoration:none; overflow:hidden; flex:1;">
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
            <span style="color:#cbd5e1; font-weight:600;">{tam_tl_formatla(parasal_hacim)}</span> <span style="color:#475569;">|</span> {saat_etiketi}
          </div>
        </div>
      </div>
      <div class="swipe-actions">
        <a href="?sw_act=analiz&sw_sym={hisse}" target="_self" class="sw-btn sw-analiz"><span>🤖</span><span>Analiz</span></a>
        <a href="?sw_act=alarm&sw_sym={hisse}" target="_self" class="sw-btn sw-alarm"><span>🔔</span><span>Alarm</span></a>
        {ucuncu_buton}
      </div>
    </div>
    """, unsafe_allow_html=True)

# SEÇİLİ HİSSE AI ANALİZ & MUM GRAFİĞİ PANELİ
if st.session_state.get("secili_veri"):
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
    ai_puan, ai_durum, ai_yorum = yapay_zeka_analizi_uret(s_fiyat, s_deg, s_rel, s_cmf, s_mfi, s_rsi, s_vwap, s_stop, s_alici, eslesme_sayaci.get(s_hisse, 1))

    with st.expander(f"🤖 #{s_hisse} AI Analiz & Mum Grafiği (Skor: {ai_puan}/100)", expanded=st.session_state.get("analiz_acik", False)):
        st.markdown(f"""
        <div class="ai-panel">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:5px;">
            <span style="font-weight:800; color:#38bdf8; font-size:15px;">#{s_hisse} • {s_fiyat:,.2f} ₺</span>
            <span style="background:#0f2942; color:#38bdf8; padding:2px 8px; border-radius:6px; font-weight:800;">SKOR: {ai_puan}/100</span>
          </div>
          <div style="font-size:12.5px; font-weight:700; margin-bottom:4px;">{ai_durum} • Hacim: <span style="color:#34d399;">{tam_tl_formatla(s_hacim)}</span> • Stop: <span style="color:#f87171;">{s_stop:.2f} ₺</span></div>
          <div style="font-size:13px; color:#cbd5e1;">{ai_yorum}</div>
        </div>
        """, unsafe_allow_html=True)
        g_periyot = st.radio("Periyot:", ["1mo", "3mo", "6mo", "1y"], index=1, horizontal=True, label_visibility="collapsed")
        fig = hisse_mum_grafigi_ciz(s_hisse, g_periyot)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

# SAYFA 1: ANASAYFA
if secilen_sayfa == "🏠 Anasayfa":
    st.markdown(f'<div style="display:flex; justify-content:space-between; align-items:center; margin:4px 2px 6px 2px;"><span style="font-size:15px; font-weight:800; color:#f8fafc;">⭐ Favorites <span style="color:#38bdf8; font-size:12px;">({len(takip_verileri)})</span></span><span style="font-size:11px; color:#64748b;">👈 İşlemler için sola kaydırın</span></div>', unsafe_allow_html=True)
    for d in takip_verileri:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=True)

    st.markdown('<div class="vt-section-box"><div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;"><span style="font-weight:800; color:#f8fafc; font-size:14px;">Canlı Endeksler</span><span style="color:#34d399; font-size:11px; font-weight:800;">• 1sn</span></div>', unsafe_allow_html=True)
    for e_kod, e_ad, e_alt in [("BIST:XU100", "BIST 100", "XU100 • Endeks Etki"), ("BIST:XU030", "BIST 30", "XU030 • Endeks Etki"), ("BIST:XU050", "BIST 50", "XU050 • Endeks Etki")]:
        ev = endeksler.get(e_kod)
        if ev:
            e_renk = "#34d399" if ev["degisim"] >= 0 else "#f87171"
            e_arti = "+" if ev["degisim"] > 0 else ""
            st.markdown(f"""
            <div style="display:flex; justify-content:space-between; align-items:center; padding:7px 4px; border-bottom:1px solid #16243d;">
              <div style="display:flex; align-items:center; gap:9px;">
                <div class="vt-logo" style="width:30px; height:30px; font-size:10px; background:#122544;">BIST</div>
                <div>
                  <div style="font-weight:800; font-size:13.5px; color:#f8fafc;">{e_ad}</div>
                  <div style="font-size:11px; color:#64748b;">{e_alt} • {ev['hacim']}</div>
                </div>
              </div>
              <div style="text-align:right;">
                <span style="font-weight:800; font-size:14px; color:#f8fafc;">{ev['fiyat']:,.1f}</span>
                <span style="font-size:12px; font-weight:800; color:{e_renk}; margin-left:6px;">{e_arti}{ev['degisim']:.2f}%</span>
              </div>
            </div>
            """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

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

# SAYFA 2: ÖZEL TARAMA MODÜLLERİM
elif secilen_sayfa == "🐋 Taramalarım":
    secilen_tarama = st.radio("Tarama Seçin:", list(STRATEJILER.keys()), horizontal=True, label_visibility="collapsed")
    liste = tum_veriler.get(secilen_tarama, [])
    st.markdown(f'<div style="display:flex; justify-content:space-between; margin:6px 2px;"><span style="font-size:14px; font-weight:800; color:#38bdf8;">{secilen_tarama} ({len(liste)})</span><span style="font-size:11px; color:#64748b;">👈 Sola kaydırın</span></div>', unsafe_allow_html=True)
    if not liste:
        st.info("Bu taramada şu an kriterlere uyan hisse bulunmuyor.")
    for d in liste:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False)

# SAYFA 3: PİYASA LİDERLERİ 30
elif secilen_sayfa == "🏆 Liderler 30":
    yukselenler, dusenler, hacimliler = piyasa_liderlerini_getir()
    l_sekme = st.radio("Liderler:", ["🚀 En Çok Yükselen 30", "🔻 En Çok Düşen 30", "💰 En Çok Hacimli 30"], horizontal=True, label_visibility="collapsed")
    hedef_l = yukselenler if "Yükselen" in l_sekme else (dusenler if "Düşen" in l_sekme else hacimliler)
    for d in hedef_l:
        sola_kaydirmali_hisse_satiri_ciz(d, silinebilir_favori=False)

# SAYFA 4: ALARMLARIM
elif secilen_sayfa == "🔔 Alarmlarım":
    st.subheader(f"🔔 Aktif Fiyat Alarmlarım ({len(st.session_state.alarmlar)})")
    if not st.session_state.alarmlar:
        st.info("Henüz kurulu alarmınız yok. Hisse satırlarını sola kaydırıp '🔔 Alarm' butonuna basarak kurabilirsiniz.")
    else:
        alarm_verileri = coklu_hisse_sorgula(list(st.session_state.alarmlar.keys()))
        for d in alarm_verileri:
            hk = str(d[0]).strip().upper()
            gf = float(d[1] or 0.0)
            hf = st.session_state.alarmlar.get(hk, gf)
            durum = "🚨 HEDEF ULAŞILDI!" if gf >= hf else f"⏳ Hedef: {hf:.2f} ₺"
            st.markdown(f'<div class="swipe-container"><div class="swipe-main"><b>#{hk} • {gf:.2f} ₺</b><span style="color:#38bdf8; font-weight:800;">{durum}</span></div></div>', unsafe_allow_html=True)
            if st.button(f"🗑️ #{hk} Alarmını Sil", key=f"del_al_{hk}"):
                del st.session_state.alarmlar[hk]
                hafizayi_kaydet()
                st.rerun()
