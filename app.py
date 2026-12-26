from datetime import datetime
import xml.etree.ElementTree as ET
import plotly.graph_objects as go
import requests
import streamlit as st
import streamlit.components.v1 as components
import yfinance as yf
from ayarlar import STRATEJILER, TR_SAAT

st.set_page_config(
    page_title="BIST AI Radar | Canlı Terminal",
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
.viewerBadge_container__1QSob,
.styles_viewerBadge__1yB5_,
div[class*="viewerBadge"],
div[class*="StatusWidget"] {
    display: none !important;
    visibility: hidden !important;
    height: 0px !important;
    opacity: 0 !important;
}

.stApp {
    background: radial-gradient(circle at top right, #0f292e 0%, #0b0f19 45%, #090d16 100%) !important;
    color: #f1f5f9 !important;
}
.block-container { padding-top: 0.4rem !important; padding-bottom: 0.8rem !important; max-width: 100% !important; }

.stButton > button, .stLinkButton > a {
    background: linear-gradient(135deg, #132a3a 0%, #1e293b 100%) !important;
    color: #f8fafc !important;
    border: 1px solid #0ea5e9 !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    font-size: 13px !important;
    padding: 0.35rem 0.6rem !important;
}
.stButton > button:hover, .stLinkButton > a:hover {
    background: linear-gradient(135deg, #059669 0%, #10b981 100%) !important;
    border-color: #34d399 !important;
    color: #ffffff !important;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #059669 0%, #10b981 100%) !important;
    color: #ffffff !important;
    border: none !important;
}

div[role="radiogroup"] {
    background-color: #111827 !important;
    padding: 6px 10px !important;
    border-radius: 10px !important;
    border: 1px solid #1e293b !important;
}
div[role="radiogroup"] label {
    color: #e2e8f0 !important;
    font-weight: 700 !important;
}

.stTextInput input, .stNumberInput input {
    background-color: #111827 !important;
    color: #f8fafc !important;
    border: 1px solid #334155 !important;
    border-radius: 8px !important;
}

.mini-ticker-bar { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
.mini-ticker { flex: 1; min-width: 150px; background: linear-gradient(145deg, #111c26 0%, #162436 100%); border: 1px solid #10b981; border-radius: 9px; padding: 8px 12px; }
.stock-card { background-color: #111827; border: 1px solid #1f2937; border-left: 4px solid #10b981; border-radius: 10px; padding: 14px; margin-bottom: 8px; }
.fav-card { background-color: #111827; border: 1px solid #334155; border-left: 4px solid #f59e0b; border-radius: 10px; padding: 12px; margin-bottom: 8px; }
.leader-card { background: linear-gradient(90deg, #111827 0%, #162033 100%); border: 1px solid #283548; border-radius: 8px; padding: 8px 12px; margin-bottom: 6px; }
.news-item { background-color: #111827; border: 1px solid #1e293b; border-left: 3px solid #38bdf8; border-radius: 7px; padding: 8px 12px; margin-bottom: 7px; font-size: 13px; }
.ai-box { background: #0f172a; border: 1px solid #10b981; border-left: 5px solid #10b981; border-radius: 10px; padding: 14px; margin-bottom: 12px; }
.green-highlight { color: #10b981; font-weight: 800; }
.red-highlight { color: #ef4444; font-weight: 800; }
.metric-pill { background-color: #1e293b; padding: 3px 9px; border-radius: 6px; font-size: 12.5px; color: #cbd5e1; display: inline-block; margin: 4px 5px 0 0; }
</style>
""", unsafe_allow_html=True)

TV_SCAN_URL = "".join(["https://", "scanner.", "tradingview.", "com/turkey/scan"])
TV_GLOBAL_URL = "".join(["https://", "scanner.", "tradingview.", "com/global/scan"])
TV_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
TG_AKD_URL = "".join(["https://", "t.me/", "ucretsizderinlikbot"])

def hacim_formatla(tl_hacim):
    if tl_hacim is None or tl_hacim <= 0:
        return "Veri Bekleniyor"
    if tl_hacim >= 1_000_000_000:
        return f"{tl_hacim / 1_000_000_000:.2f} MİLYAR TL"
    elif tl_hacim >= 1_000_000:
        return f"{tl_hacim / 1_000_000:.1f} MİLYON TL"
    elif tl_hacim >= 1_000:
        return f"{tl_hacim / 1_000:.0f} BİN TL"
    return f"{tl_hacim:.0f} TL"

def lot_formatla(lot_miktar):
    if lot_miktar >= 1_000_000:
        return f"{lot_miktar / 1_000_000:.2f}M LOT"
    elif lot_miktar >= 1_000:
        return f"{lot_miktar / 1_000:.0f}K LOT"
    return f"{lot_miktar:.0f} LOT"

@st.cache_data(ttl=300)
def canli_borsa_haberleri_getir():
    haberler = []
    rss_kaynaklar = [
        "".join(["https://", "news.google.", "com/rss/search?q=Borsa+Istanbul+OR+BIST+100+OR+KAP+hisse&hl=tr&gl=TR&ceid=TR:tr"]),
        "".join(["https://", "www.bloomberght.", "com/rss"]),
    ]
    for url in rss_kaynaklar:
        try:
            r = requests.get(url, headers=TV_HEADERS, timeout=8)
            if r.status_code == 200:
                root = ET.fromstring(r.content)
                for item in root.findall(".//item")[:12]:
                    baslik_el = item.find("title")
                    link_el = item.find("link")
                    tarih_el = item.find("pubDate")
                    if baslik_el is not None and baslik_el.text:
                        temiz_baslik = baslik_el.text.strip()
                        if temiz_baslik not in [h["baslik"] for h in haberler]:
                            haberler.append({
                                "baslik": temiz_baslik,
                                "link": link_el.text.strip() if link_el is not None and link_el.text else "".join(["https://", "www.kap.", "org.tr"]),
                                "tarih": tarih_el.text[:16] if tarih_el is not None and tarih_el.text else "Güncel",
                            })
            if len(haberler) >= 10:
                break
        except Exception:
            continue
    return haberler[:12]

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
def piyasa_ozet_getir():
    hedefler = [
        ("BIST:XU100", "🏛️ BIST 100 ENDEKSİ"),
        ("BIST:XU030", "📊 BIST 30 ENDEKSİ"),
        ("FX:USDTRY", "💵 DOLAR / TL"),
    ]
    sonuc = {}

    toplam_bist_tl = 0.0
    ilk30_bist_tl = 0.0
    try:
        r_hacim = requests.post(
            TV_SCAN_URL,
            json={
                "filter": [
                    {"left": "exchange", "operation": "equal", "right": "BIST"},
                    {"left": "type", "operation": "equal", "right": "stock"},
                ],
                "markets": ["turkey"],
                "symbols": {"query": {"types": []}, "tickers": []},
                "columns": ["Value.Traded"],
                "sort": {"sortBy": "Value.Traded", "sortOrder": "desc"},
                "range": [0, 600],
            },
            headers=TV_HEADERS,
            timeout=10,
        )
        if r_hacim.status_code == 200:
            degerler = [float(x["d"][0] or 0.0) for x in r_hacim.json().get("data", []) if x.get("d")]
            toplam_bist_tl = sum(degerler)
            ilk30_bist_tl = sum(degerler[:30])
    except Exception:
        pass

    try:
        r = requests.post(
            TV_SCAN_URL,
            json={
                "symbols": {"tickers": ["BIST:XU100", "BIST:XU030"], "query": {"types": []}},
                "columns": ["name", "close", "change"],
            },
            headers=TV_HEADERS,
            timeout=10,
        )
        if r.status_code == 200:
            for item in r.json().get("data", []):
                sembol = item.get("s", "")
                d = item.get("d", [])
                if len(d) >= 3 and d[1] is not None:
                    fiyat = float(d[1])
                    degisim = float(d[2] or 0.0)
                    tl_hacim = toplam_bist_tl if "XU100" in sembol else ilk30_bist_tl
                    sonuc[sembol] = {
                        "fiyat": f"{fiyat:,.2f}",
                        "degisim": degisim,
                        "alt_bilgi": f"💰 Hacim: {hacim_formatla(tl_hacim)}",
                    }
    except Exception:
        pass

    try:
        r2 = requests.post(
            TV_GLOBAL_URL,
            json={
                "symbols": {"tickers": ["FX:USDTRY"], "query": {"types": []}},
                "columns": ["name", "close", "change"],
            },
            headers=TV_HEADERS,
            timeout=10,
        )
        if r2.status_code == 200:
            for item in r2.json().get("data", []):
                d = item.get("d", [])
                if len(d) >= 3 and d[1] is not None:
                    sonuc["FX:USDTRY"] = {
                        "fiyat": f"{float(d[1]):,.2f} TL",
                        "degisim": float(d[2] or 0.0),
                        "alt_bilgi": "Serbest Piyasa Kur",
                    }
    except Exception:
        pass

    return hedefler, sonuc

@st.cache_data(ttl=45)
def tek_hisse_sorgula(sembol):
    temiz = sembol.strip().upper().replace("#", "")
    sorgu = {
        "symbols": {"tickers": [f"BIST:{temiz}"], "query": {"types": []}},
        "columns": [
            "name", "close", "change", "relative_volume_10d_calc",
            "high", "low", "volume", "ChaikinMoneyFlow",
            "MoneyFlow", "RSI", "VWAP",
        ],
    }
    try:
        r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, timeout=10)
        if r.status_code == 200:
            data = r.json().get("data", [])
            if data and len(data[0].get("d", [])) >= 11:
                return data[0]["d"]
    except Exception:
        pass
    return None

@st.cache_data(ttl=45)
def coklu_hisse_sorgula(sembol_listesi):
    if not sembol_listesi:
        return []
    tickers = [f"BIST:{s.strip().upper()}" for s in sembol_listesi]
    sorgu = {
        "symbols": {"tickers": tickers, "query": {"types": []}},
        "columns": [
            "name", "close", "change", "relative_volume_10d_calc",
            "high", "low", "volume", "ChaikinMoneyFlow",
            "MoneyFlow", "RSI", "VWAP",
        ],
    }
    try:
        r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, timeout=10)
        if r.status_code == 200:
            return [item["d"] for item in r.json().get("data", []) if len(item.get("d", [])) >= 11]
    except Exception:
        pass
    return []
@st.cache_data(ttl=60)
def piyasa_liderlerini_getir():
    temel_filtre = [
        {"left": "exchange", "operation": "equal", "right": "BIST"},
        {"left": "type", "operation": "equal", "right": "stock"},
    ]
    kolonlar = [
        "name", "close", "change", "relative_volume_10d_calc",
        "high", "low", "volume", "ChaikinMoneyFlow",
        "MoneyFlow", "RSI", "VWAP", "Value.Traded",
    ]

    def liste_cek(sort_col, sort_order):
        sorgu = {
            "filter": temel_filtre,
            "options": {"lang": "tr"},
            "markets": ["turkey"],
            "symbols": {"query": {"types": []}, "tickers": []},
            "columns": kolonlar,
            "sort": {"sortBy": sort_col, "sortOrder": sort_order},
            "range": [0, 30],
        }
        try:
            r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, timeout=12)
            if r.status_code == 200:
                return [item["d"] for item in r.json().get("data", []) if len(item.get("d", [])) >= 12]
        except Exception:
            pass
        return []

    return liste_cek("change", "desc"), liste_cek("change", "asc"), liste_cek("Value.Traded", "desc")

@st.cache_data(ttl=45)
def canli_tarama_yap():
    tum_veriler = {}
    eslesme_sayaci = {}

    for strateji_adi, filtreler in STRATEJILER.items():
        sorgu = {
            "filter": filtreler,
            "options": {"lang": "tr"},
            "markets": ["turkey"],
            "symbols": {"query": {"types": []}, "tickers": []},
            "columns": [
                "name", "close", "change", "relative_volume_10d_calc",
                "high", "low", "volume", "ChaikinMoneyFlow",
                "MoneyFlow", "RSI", "VWAP",
            ],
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
                if len(d) < 11 or d[0] is None or d[1] is None:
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
        guclu.append(f"işlem hacmi ortalamasının {rel_hacim:.2f} katına çıkarak güçlü talep gördü")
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
        guclu.append(f"gün içi alıcı baskısı %{alici_orani} ile çok güçlü")
    elif alici_orani < 45:
        puan -= 10
        riskler.append(f"gün içi satış baskısı (%{alici_orani}) mevcut")

    if 52 <= rsi <= 70:
        puan += 6
        guclu.append(f"RSI ({rsi}) ideal yükseliş bölgesinde")
    elif rsi > 75:
        puan -= 7
        riskler.append(f"RSI ({rsi}) aşırı alım sınırında")

    if fiyat > vwap:
        puan += 5
        guclu.append(f"fiyat maliyetinin ({vwap:.2f} TL) üzerinde tutunuyor")
    else:
        puan -= 7
        riskler.append(f"fiyat maliyetinin ({vwap:.2f} TL) altında")

    puan = max(10, min(99, puan))
    durum = "🟢 ÇOK GÜÇLÜ İVME" if puan >= 80 else ("🟢 POZİTİF GÖRÜNÜM" if puan >= 65 else ("🟡 DİKKATLİ TAKİP" if puan >= 45 else "🔴 ZAYIF / SATIŞ BASKILI"))
    ozet = (", ".join(guclu).capitalize() + ".") if guclu else "Göstergeler dengeli seyrediyor."
    ek = (" ⚠️ Dikkat: " + "; ".join(riskler) + ".") if riskler else f" 🛡️ {vwap:.2f} TL maliyet üzerinde kalındıkça {stop:.2f} TL stop seviyesiyle pozitif yapı korunur."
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
            x=df.index,
            open=df["Open"],
            high=df["High"],
            low=df["Low"],
            close=df["Close"],
            name=sembol,
            increasing_line_color="#10b981",
            decreasing_line_color="#ef4444",
        ))
        fig.add_trace(go.Scatter(x=df.index, y=df["SMA20"], line=dict(color="#38bdf8", width=1.5), name="20G Ort."))
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_UP"], line=dict(color="rgba(148,163,184,0.5)", width=1, dash="dot"), name="BB Üst"))
        fig.add_trace(go.Scatter(x=df.index, y=df["BB_LOW"], line=dict(color="rgba(148,163,184,0.5)", width=1, dash="dot"), name="BB Alt"))

        fig.update_layout(
            title=f"📈 #{sembol} Canlı Mum Grafiği & Bollinger Bantları",
            template="plotly_dark",
            paper_bgcolor="#0b0f19",
            plot_bgcolor="#111827",
            height=410,
            margin=dict(l=10, r=10, t=40, b=10),
            xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1),
        )
        return fig
    except Exception:
        return None

def hafizayi_yukle():
    qp = st.query_params
    if "takip_listesi" not in st.session_state:
        if "takip" in qp and qp["takip"]:
            st.session_state.takip_listesi = [x.strip().upper() for x in qp["takip"].split(",") if x.strip()]
        else:
            st.session_state.takip_listesi = ["THYAO", "ASELS", "ORZAX"]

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

    if "silinen_hisseler" not in st.session_state:
        if "gizli" in qp and qp["gizli"]:
            st.session_state.silinen_hisseler = {x.strip().upper() for x in qp["gizli"].split(",") if x.strip()}
        else:
            st.session_state.silinen_hisseler = set()

    if "devre_zamanlari" not in st.session_state:
        st.session_state.devre_zamanlari = {}

def hafizayi_kaydet():
    if st.session_state.takip_listesi:
        st.query_params["takip"] = ",".join(st.session_state.takip_listesi)
    elif "takip" in st.query_params:
        del st.query_params["takip"]

    if st.session_state.alarmlar:
        st.query_params["alarm"] = ",".join([f"{k}:{v}" for k, v in st.session_state.alarmlar.items()])
    elif "alarm" in st.query_params:
        del st.query_params["alarm"]

    if st.session_state.silinen_hisseler:
        st.query_params["gizli"] = ",".join(st.session_state.silinen_hisseler)
    elif "gizli" in st.query_params:
        del st.query_params["gizli"]

hafizayi_yukle()

def canli_saat_ve_ust_bar_goster(seans_acik):
    durum_yazi = "🟢 PİYASA AÇIK • CANLI" if seans_acik else "🟡 SEANS DIŞI • HAZIR"
    durum_renk = "#10b981" if seans_acik else "#fbbf24"
    html_bar = f"""
    <div style="background:linear-gradient(90deg, #0d2b2a 0%, #111f36 50%, #0f2942 100%); border:1px solid #10b981; border-radius:10px; padding:10px 16px; display:flex; justify-content:space-between; align-items:center; font-family:'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; color:#f8fafc;">
      <div>
        <span style="font-size:18px; font-weight:800; letter-spacing:0.6px; color:#34d399;">⚡ BIST AI RADAR TERMİNALİ</span>
        <span style="margin-left:10px; font-size:11.5px; font-weight:800; color:{durum_renk}; background:rgba(11,15,25,0.85); padding:3px 9px; border-radius:6px; border:1px solid {durum_renk};">{durum_yazi}</span>
      </div>
      <div style="text-align:right; display:flex; align-items:center; gap:10px;">
        <span id="live_date" style="font-size:12.5px; font-weight:700; color:#a7f3d0;"></span>
        <span id="live_clock" style="font-family:'Courier New', Courier, monospace; font-size:19px; font-weight:900; letter-spacing:1.5px; color:#10b981; background:#061118; padding:4px 12px; border-radius:7px; border:1px solid #10b981; box-shadow:0 0 8px rgba(16,185,129,0.25);">00:00:00</span>
      </div>
    </div>
    <script>
      function updateLiveClock() {{
        const now = new Date();
        const optsTime = {{ timeZone: 'Europe/Istanbul', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }};
        const optsDate = {{ timeZone: 'Europe/Istanbul', day: '2-digit', month: '2-digit', year: 'numeric' }};
        const tEl = document.getElementById('live_clock');
        const dEl = document.getElementById('live_date');
        if (tEl) tEl.textContent = now.toLocaleTimeString('tr-TR', optsTime) + ' TSİ';
        if (dEl) dEl.textContent = '📅 ' + now.toLocaleDateString('tr-TR', optsDate);
      }}
      setInterval(updateLiveClock, 1000);
      updateLiveClock();
    </script>
    """
    components.html(html_bar, height=58)

def canli_geri_sayim_goster(hisse_kodu, baslangic_ts, yon_etiketi, fiyat, degisim):
    bitis_ts_ms = int((baslangic_ts + 900) * 1000)
    renk = "#10b981" if "YUKARI" in yon_etiketi else "#ef4444"
    arti = "+" if degisim > 0 else ""
    html_sayac = f"""
    <div style="background:#111827; border:1px solid {renk}; border-left:5px solid {renk}; border-radius:8px; padding:8px 14px; font-family:sans-serif; color:#f8fafc; display:flex; justify-content:space-between; align-items:center;">
      <div>
        <span style="font-weight:800; color:{renk};">{yon_etiketi}</span> &nbsp;|&nbsp;
        <b style="font-size:15px;">#{hisse_kodu}</b> ({fiyat:.2f} TL ➔ <b style="color:{renk};">{arti}%{degisim:.2f}</b>)
      </div>
      <div style="background:#1e293b; padding:4px 10px; border-radius:6px; font-weight:800; color:#fbbf24; font-size:14px; font-family:'Courier New', monospace;">
        ⏳ AÇILIŞA: <span id="cd_{hisse_kodu}">15:00</span>
      </div>
    </div>
    <script>
      const target_{hisse_kodu} = {bitis_ts_ms};
      function updateTimer_{hisse_kodu}() {{
        const now = new Date().getTime();
        const diff = target_{hisse_kodu} - now;
        const el = document.getElementById("cd_{hisse_kodu}");
        if (!el) return;
        if (diff <= 0) {{
          el.innerHTML = "✅ SEANS AÇILDI";
          el.style.color = "#10b981";
          return;
        }}
        const m = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const s = Math.floor((diff % (1000 * 60)) / 1000);
        el.innerHTML = (m < 10 ? "0" + m : m) + ":" + (s < 10 ? "0" + s : s);
      }}
      setInterval(updateTimer_{hisse_kodu}, 1000);
      updateTimer_{hisse_kodu}();
    </script>
    """
    components.html(html_sayac, height=48)

simdi_tr = datetime.now(TR_SAAT)
seans_acik = simdi_tr.weekday() < 5 and ((simdi_tr.hour == 10 and simdi_tr.minute >= 0) or (11 <= simdi_tr.hour <= 17) or (simdi_tr.hour == 18 and simdi_tr.minute <= 10))

top_c1, top_c2 = st.columns([5, 1])
with top_c1:
    canli_saat_ve_ust_bar_goster(seans_acik)
with top_c2:
    if st.button("🔄 YENİLE", use_container_width=True, type="primary"):
        st.cache_data.clear()
        st.rerun()

hedef_piyasalar, piyasa_verileri = piyasa_ozet_getir()
kartlar_html = '<div class="mini-ticker-bar">'
for sembol_kod, baslik_adi in hedef_piyasalar:
    veri = piyasa_verileri.get(sembol_kod)
    if veri:
        renk = "#10b981" if veri["degisim"] >= 0 else "#ef4444"
        arti = "+" if veri["degisim"] > 0 else ""
        kartlar_html += f'<div class="mini-ticker"><div style="display:flex;justify-content:space-between;align-items:center;"><span style="font-size:11.5px;color:#94a3b8;font-weight:700;">{baslik_adi}</span><span style="font-size:12px;font-weight:800;color:{renk};">{arti}%{veri["degisim"]:.2f}</span></div><div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:3px;"><span style="font-size:16px;font-weight:800;color:#f8fafc;">{veri["fiyat"]}</span><span style="font-size:12px;color:#34d399;font-weight:800;">{veri["alt_bilgi"]}</span></div></div>'
    else:
        kartlar_html += f'<div class="mini-ticker"><span style="font-size:11.5px;color:#94a3b8;font-weight:700;">{baslik_adi}</span><div style="font-size:12px;color:#64748b;">Güncelleniyor...</div></div>'
kartlar_html += "</div>"
st.markdown(kartlar_html, unsafe_allow_html=True)

haber_listesi = canli_borsa_haberleri_getir()
if haber_listesi:
    kayan_metin = " &nbsp;&nbsp;•&nbsp;&nbsp; ".join([f"📰 {h['baslik']}" for h in haber_listesi[:6]])
    st.markdown(
        f'<div style="background:#0f172a;border:1px solid #1e293b;border-radius:7px;padding:5px 12px;margin-bottom:10px;font-size:12.5px;color:#cbd5e1;"><marquee behavior="scroll" direction="left" scrollamount="5">{kayan_metin}</marquee></div>',
        unsafe_allow_html=True,
    )

tum_veriler, eslesme_sayaci = canli_tarama_yap()
takip_verileri = coklu_hisse_sorgula(st.session_state.takip_listesi)

izlenen_tum_kartlar = {}
for liste in tum_veriler.values():
    for item in liste:
        izlenen_tum_kartlar[str(item[0]).strip().upper()] = item
for item in takip_verileri:
    izlenen_tum_kartlar[str(item[0]).strip().upper()] = item

devre_kesici_uyarilari = []
su_an_ts = datetime.now().timestamp()

for h_kod, item in izlenen_tum_kartlar.items():
    fiyat = float(item[1] or 0.0)
    degisim = float(item[2] or 0.0)
    yuksek = float(item[4] or fiyat)
    zirve_kayip = ((fiyat - yuksek) / yuksek * 100) if yuksek > 0 else 0.0

    if degisim >= 7.5:
        if h_kod not in st.session_state.devre_zamanlari:
            st.session_state.devre_zamanlari[h_kod] = su_an_ts
        devre_kesici_uyarilari.append((h_kod, st.session_state.devre_zamanlari[h_kod], "🚀 YUKARI DEVRE KESİCİ / TAVAN", fiyat, degisim))
    elif degisim <= -4.5 or zirve_kayip <= -5.0:
        if h_kod not in st.session_state.devre_zamanlari:
            st.session_state.devre_zamanlari[h_kod] = su_an_ts
        devre_kesici_uyarilari.append((h_kod, st.session_state.devre_zamanlari[h_kod], "🚨 AŞAĞI DEVRE KESİCİ / SERT SATIŞ", fiyat, degisim))

if devre_kesici_uyarilari:
    for dk_kod, dk_ts, dk_yon, dk_fiyat, dk_deg in devre_kesici_uyarilari:
        canli_geri_sayim_goster(dk_kod, dk_ts, dk_yon, dk_fiyat, dk_deg)

s_col1, s_col2, s_col3 = st.columns([3, 1, 1])
with s_col1:
    aranan = st.text_input("AI Hisse Sorgula", placeholder="İstediğiniz BIST hissesini yazın (Örn: THYAO, ASELS, SASA, ORZAX)...", label_visibility="collapsed")
with s_col2:
    if st.button("🤖 AI ANALİZ ET", use_container_width=True) and aranan.strip():
        bulunan = tek_hisse_sorgula(aranan)
        if bulunan:
            st.session_state.secili_veri = bulunan
        else:
            st.warning(f"⚠️ '{aranan.upper()}' BIST'te bulunamadı.")
with s_col3:
    if st.button("⭐ KALICI KAYDET", use_container_width=True) and aranan.strip():
        temiz_kod = aranan.strip().upper().replace("#", "")
        if temiz_kod not in st.session_state.takip_listesi:
            if tek_hisse_sorgula(temiz_kod):
                st.session_state.takip_listesi.append(temiz_kod)
                hafizayi_kaydet()
                st.toast(f"⭐ #{temiz_kod} kalıcı olarak Takip Listesine kaydedildi!")
                st.rerun()
            else:
                st.warning(f"⚠️ '{temiz_kod}' geçerli bir BIST hissesi değil.")

secim_secenekleri = list(STRATEJILER.keys()) + [
    f"⭐ TAKİP LİSTEM ({len(st.session_state.takip_listesi)})",
    f"🔔 ALARMLARIM ({len(st.session_state.alarmlar)})",
    "📰 PİYASA HABERLERİ",
]
secilen_sekme = st.radio("Bölüm Seçin:", secim_secenekleri, horizontal=True)

if secilen_sekme in STRATEJILER:
    ham_liste = tum_veriler.get(secilen_sekme, [])
    aktif_liste = [d for d in ham_liste if str(d[0]).strip().upper() not in st.session_state.silinen_hisseler]
elif secilen_sekme.startswith("⭐ TAKİP LİSTEM"):
    aktif_liste = takip_verileri
elif secilen_sekme.startswith("🔔 ALARMLARIM"):
    aktif_liste = coklu_hisse_sorgula(list(st.session_state.alarmlar.keys()))
else:
    aktif_liste = tum_veriler.get(list(STRATEJILER.keys())[0], [])

if "secili_veri" not in st.session_state or not st.session_state.secili_veri:
    st.session_state.secili_veri = aktif_liste[0] if aktif_liste else tek_hisse_sorgula("THYAO")

sol_panel, sag_panel = st.columns([1.15, 1.35])

with sol_panel:
    if secilen_sekme in STRATEJILER and st.session_state.silinen_hisseler:
        if st.button(f"♻️ Gizlenen {len(st.session_state.silinen_hisseler)} Hisseyi Geri Getir"):
            st.session_state.silinen_hisseler.clear()
            hafizayi_kaydet()
            st.rerun()

    if secilen_sekme == "📰 PİYASA HABERLERİ":
        st.subheader("📰 Canlı BIST & Ekonomi Haberleri")
        if not haber_listesi:
            st.info("Haber akışı şu an güncelleniyor...")
        else:
            for h in haber_listesi:
                st.markdown(
                    f'<div class="news-item"><div style="font-weight:700;color:#f8fafc;">{h["baslik"]}</div><div style="margin-top:4px;font-size:11.5px;color:#94a3b8;">🕒 {h["tarih"]} &nbsp;|&nbsp; <a href="{h["link"]}" target="_blank" style="color:#38bdf8;text-decoration:none;">Haberi Oku ↗</a></div></div>',
                    unsafe_allow_html=True,
                )

    elif secilen_sekme.startswith("🔔 ALARMLARIM"):
        st.subheader(f"🔔 Aktif Fiyat Alarmlarım ({len(st.session_state.alarmlar)})")
        if not st.session_state.alarmlar:
            st.info("Henüz kurulu alarmınız yok. Sağ panelden veya kartlardaki '🔔' butonundan kurabilirsiniz.")
        else:
            for d in aktif_liste:
                h_kod = str(d[0]).strip().upper()
                g_fiyat = float(d[1])
                hedef_fiyat = st.session_state.alarmlar.get(h_kod, g_fiyat)
                tetiklendi = g_fiyat >= hedef_fiyat
                durum_yazi = "🚨 HEDEF FİYATA ULAŞTI!" if tetiklendi else f"⏳ Hedef: {hedef_fiyat:.2f} TL"
                st.markdown(
                    f'<div class="fav-card"><div style="display:flex;justify-content:space-between;"><b style="font-size:17px;color:#38bdf8;">#{h_kod} • {g_fiyat:.2f} TL</b><b style="color:{"#10b981" if tetiklendi else "#fbbf24"};">{durum_yazi}</b></div></div>',
                    unsafe_allow_html=True,
                )
                ac1, ac2 = st.columns([2, 1])
                with ac1:
                    if st.button(f"📈 {h_kod} Aç", key=f"al_ac_{h_kod}", use_container_width=True):
                        st.session_state.secili_veri = d
                with ac2:
                    if st.button("🗑️ Sil", key=f"al_sil_{h_kod}", use_container_width=True):
                        del st.session_state.alarmlar[h_kod]
                        hafizayi_kaydet()
                        st.rerun()

    elif secilen_sekme.startswith("⭐ TAKİP LİSTEM"):
        st.subheader(f"⭐ Kalıcı Takip Listem ({len(aktif_liste)} Hisse)")
        if not aktif_liste:
            st.info("Takip listeniz boş. Arama kutusundan veya tarama kartlarından '⭐' butonuna basarak kalıcı kaydedebilirsiniz.")
        else:
            for d in aktif_liste:
                hisse = str(d[0]).strip().upper()
                fiyat = float(d[1])
                degisim = float(d[2] or 0.0)
                rel_hacim = float(d[3] or 0.0)
                yuksek = float(d[4] or fiyat)
                dusuk = float(d[5] or fiyat)
                lot = float(d[6] or 0.0)
                cmf = float(d[7] or 0.0)
                mfi = int(round(float(d[8] or 0)))
                rsi = int(round(float(d[9] or 0)))
                vwap = float(d[10] or fiyat)

                aralik = yuksek - dusuk
                alici = max(0, min(100, int(round(((fiyat - dusuk) / aralik) * 100)))) if aralik > 0 else 100
                stop = round(vwap * 0.99, 2)
                ai_puan, _, _ = yapay_zeka_analizi_uret(fiyat, degisim, rel_hacim, cmf, mfi, rsi, vwap, stop, alici, 1)
                deg_renk = "green-highlight" if degisim >= 0 else "red-highlight"
                arti = "+" if degisim > 0 else ""

                devre_etiketi = ""
                if degisim >= 7.5:
                    devre_etiketi = " <span style='background:#065f46;color:#34d399;padding:2px 6px;border-radius:4px;font-size:11px;'>🚀 YUKARI DEVRE</span>"
                elif degisim <= -4.5:
                    devre_etiketi = " <span style='background:#7f1d1d;color:#fca5a5;padding:2px 6px;border-radius:4px;font-size:11px;'>🚨 AŞAĞI DEVRE</span>"

                kart_html = f'<div class="fav-card"><div style="display:flex;justify-content:space-between;align-items:center;"><div><span style="font-size:18px;font-weight:800;color:#fbbf24;">⭐ #{hisse}</span><span style="font-size:16px;font-weight:700;margin-left:6px;">{fiyat:.2f} TL</span>{devre_etiketi}</div><span class="{deg_renk}">{arti}%{degisim:.2f}</span></div><div style="margin-top:5px;"><span class="metric-pill">🤖 AI: <b>{ai_puan}/100</b></span><span class="metric-pill">🧭 VWAP: <b>{vwap:.2f}</b></span><span class="metric-pill">🛑 STOP: <span class="red-highlight">{stop:.2f}</span></span></div><div style="margin-top:5px;font-size:12px;color:#94a3b8;">📊 Hacim: <span class="green-highlight">{hacim_formatla(lot * fiyat)}</span> • <b>{rel_hacim:.2f}X</b></div></div>'
                st.markdown(kart_html, unsafe_allow_html=True)

                fb1, fb2, fb3, fb4 = st.columns([2, 1, 1, 1])
                with fb1:
                    if st.button("🤖 Analiz", key=f"fav_btn_{hisse}", use_container_width=True):
                        st.session_state.secili_veri = d
                with fb2:
                    st.link_button("📊 AKD", TG_AKD_URL, use_container_width=True)
                with fb3:
                    if st.button("🔔", key=f"fav_al_{hisse}", use_container_width=True, help="Alarm Kur"):
                        st.session_state.alarmlar[hisse] = round(fiyat * 1.03, 2)
                        hafizayi_kaydet()
                        st.toast(f"🔔 #{hisse} için {round(fiyat * 1.03, 2)} TL hedef alarmı kaydedildi!")
                        st.rerun()
                with fb4:
                    if st.button("🗑️", key=f"del_fav_{hisse}", use_container_width=True, help="Listeden Sil"):
                        st.session_state.takip_listesi.remove(hisse)
                        hafizayi_kaydet()
                        st.rerun()

    else:
        st.subheader(f"📋 {secilen_sekme} ({len(aktif_liste)})")
        if not aktif_liste:
            st.info("Bu taramada şu an eşleşen hisse bulunmuyor.")
        else:
            for d in aktif_liste:
                hisse = str(d[0]).strip().upper()
                fiyat = float(d[1])
                degisim = float(d[2] or 0.0)
                rel_hacim = float(d[3] or 0.0)
                yuksek = float(d[4] or fiyat)
                dusuk = float(d[5] or fiyat)
                lot = float(d[6] or 0.0)
                cmf = float(d[7] or 0.0)
                mfi = int(round(float(d[8] or 0)))
                rsi = int(round(float(d[9] or 0)))
                vwap = float(d[10] or fiyat)

                onay = eslesme_sayaci.get(hisse, 1)
                aralik = yuksek - dusuk
                alici = max(0, min(100, int(round(((fiyat - dusuk) / aralik) * 100)))) if aralik > 0 else 100
                stop = round(vwap * 0.99, 2)
                ai_puan, _, _ = yapay_zeka_analizi_uret(fiyat, degisim, rel_hacim, cmf, mfi, rsi, vwap, stop, alici, onay)

                devre_etiketi = ""
                if degisim >= 7.5:
                    devre_etiketi = " <span style='background:#065f46;color:#34d399;padding:2px 6px;border-radius:4px;font-size:11px;'>🚀 YUKARI DEVRE</span>"
                elif degisim <= -4.5:
                    devre_etiketi = " <span style='background:#7f1d1d;color:#fca5a5;padding:2px 6px;border-radius:4px;font-size:11px;'>🚨 AŞAĞI DEVRE</span>"

                kart_html = f'<div class="stock-card"><div style="display:flex;justify-content:space-between;align-items:center;"><div><span style="font-size:19px;font-weight:800;color:#10b981;">#{hisse}</span><span style="font-size:17px;font-weight:700;margin-left:6px;">{fiyat:.2f} TL</span>{devre_etiketi}</div><span class="green-highlight">+%{degisim:.2f}</span></div><div style="margin-top:5px;"><span class="metric-pill">🤖 AI: <b>{ai_puan}/100</b></span><span class="metric-pill">⚖️ Alıcı: <b>%{alici}</b></span><span class="metric-pill">🧭 VWAP: <b>{vwap:.2f}</b></span><span class="metric-pill">🛑 STOP: <span class="red-highlight">{stop:.2f}</span></span></div><div style="margin-top:5px;font-size:12.5px;">📊 Hacim: <span class="green-highlight">{hacim_formatla(lot * fiyat)}</span> • <span class="green-highlight">{lot_formatla(lot)}</span> • <b>{rel_hacim:.2f}X</b></div></div>'
                st.markdown(kart_html, unsafe_allow_html=True)

                b1, b2, b3, b4, b5 = st.columns([1.8, 1.2, 0.8, 0.8, 0.8])
                with b1:
                    if st.button("🤖 Analiz", key=f"btn_{secilen_sekme}_{hisse}", use_container_width=True):
                        st.session_state.secili_veri = d
                with b2:
                    st.link_button("📊 AKD", TG_AKD_URL, use_container_width=True)
                with b3:
                    if st.button("⭐", key=f"add_fav_{secilen_sekme}_{hisse}", use_container_width=True, help="Kalıcı Takibe Kaydet"):
                        if hisse not in st.session_state.takip_listesi:
                            st.session_state.takip_listesi.append(hisse)
                            hafizayi_kaydet()
                            st.toast(f"⭐ #{hisse} kalıcı olarak kaydedildi!")
                            st.rerun()
                with b4:
                    if st.button("🔔", key=f"al_btn_{secilen_sekme}_{hisse}", use_container_width=True, help="+%3 Hedef Alarmı Kur"):
                        st.session_state.alarmlar[hisse] = round(fiyat * 1.03, 2)
                        hafizayi_kaydet()
                        st.toast(f"🔔 #{hisse} için {round(fiyat * 1.03, 2)} TL hedef alarmı kaydedildi!")
                        st.rerun()
                with b5:
                    if st.button("🗑️", key=f"del_tar_{secilen_sekme}_{hisse}", use_container_width=True, help="Listeden Sil"):
                        st.session_state.silinen_hisseler.add(hisse)
                        hafizayi_kaydet()
                        st.rerun()

with sag_panel:
    if st.session_state.get("secili_veri"):
        sd = st.session_state.secili_veri
        s_hisse = str(sd[0]).strip().upper()
        s_fiyat = float(sd[1])
        s_deg = float(sd[2] or 0.0)
        s_rel = float(sd[3] or 0.0)
        s_yuk = float(sd[4] or s_fiyat)
        s_dus = float(sd[5] or s_fiyat)
        s_lot = float(sd[6] or 0.0)
        s_cmf = float(sd[7] or 0.0)
        s_mfi = int(round(float(sd[8] or 0)))
        s_rsi = int(round(float(sd[9] or 0)))
        s_vwap = float(sd[10] or s_fiyat)
        s_stop = round(s_vwap * 0.99, 2)
        s_aralik = s_yuk - s_dus
        s_alici = max(0, min(100, int(round(((s_fiyat - s_dus) / s_aralik) * 100)))) if s_aralik > 0 else 100
        s_onay = eslesme_sayaci.get(s_hisse, 1)

        ai_puan, ai_durum, ai_yorum = yapay_zeka_analizi_uret(
            s_fiyat, s_deg, s_rel, s_cmf, s_mfi, s_rsi, s_vwap, s_stop, s_alici, s_onay
        )

        st.markdown(
            f'<div class="ai-box"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;"><span style="font-size:16px;font-weight:800;color:#60a5fa;">🤖 AI TEKNİK DEĞERLENDİRME (#{s_hisse} • {s_fiyat:.2f} TL)</span><span style="background:#064e3b;color:#34d399;padding:3px 9px;border-radius:8px;font-weight:800;">SKOR: {ai_puan}/100</span></div><div style="font-weight:700;margin-bottom:4px;">{ai_durum} | Hacim: <span style="color:#10b981;">{hacim_formatla(s_lot * s_fiyat)}</span></div><div style="font-size:13.5px;color:#cbd5e1;">{ai_yorum}</div></div>',
            unsafe_allow_html=True,
        )

        tv_full_url = "".join(["https://", "tr.tradingview.", "com/chart/?symbol=BIST%3A", s_hisse])
        d_col1, d_col2, d_col3 = st.columns([1, 1.5, 1.5])
        with d_col1:
            st.code(s_hisse, language=None)
        with d_col2:
            st.link_button(f"📊 #{s_hisse} Derinlik / AKD Bak", TG_AKD_URL, use_container_width=True)
        with d_col3:
            st.link_button(f"📈 #{s_hisse} Tam Ekran TV", tv_full_url, use_container_width=True)

        g_periyot = st.radio("Grafik Aralığı:", ["1mo", "3mo", "6mo", "1y"], index=1, horizontal=True, label_visibility="collapsed")
        fig = hisse_mum_grafigi_ciz(s_hisse, g_periyot)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info(f"#{s_hisse} için mum grafiği verisi yükleniyor, yukarıdaki 'Tam Ekran TV' butonunu da kullanabilirsiniz.")

        with st.expander(f"🔔 #{s_hisse} İçin Özel Fiyat Alarmı Kur", expanded=False):
            al_c1, al_c2 = st.columns([2, 1])
            with al_c1:
                yeni_hedef = st.number_input("Hedef Fiyat (TL):", min_value=0.01, value=round(s_fiyat * 1.03, 2), step=0.10, key=f"inp_al_{s_hisse}")
            with al_c2:
                st.write("")
                if st.button("🔔 Alarmı Kaydet", key=f"save_al_{s_hisse}", use_container_width=True):
                    st.session_state.alarmlar[s_hisse] = yeni_hedef
                    hafizayi_kaydet()
                    st.toast(f"🔔 #{s_hisse} için {yeni_hedef:.2f} TL alarmı kaydedildi!")
                    st.rerun()

st.markdown("---")
st.subheader("📊 BIST Gün İçi Piyasa Liderleri (İlk 30 Hisse • Parasal İşlem Hacimli)")
yukselenler, dusenler, hacimliler = piyasa_liderlerini_getir()

lider_sekme = st.radio(
    "Lider Listesi Seçin:",
    ["🚀 En Çok Yükselen 30", "🔻 En Çok Düşen 30", "💰 En Çok Hacimli 30"],
    horizontal=True,
    label_visibility="collapsed",
)

secili_lider_liste = yukselenler if "Yükselen" in lider_sekme else (dusenler if "Düşen" in lider_sekme else hacimliler)
tip_kod = "y" if "Yükselen" in lider_sekme else ("d" if "Düşen" in lider_sekme else "h")

with st.container(height=540):
    for idx, item in enumerate(secili_lider_liste, start=1):
        hk = str(item[0]).strip().upper()
        hf = float(item[1] or 0.0)
        hd = float(item[2] or 0.0)
        hl = float(item[6] or 0.0)
        ph = float(item[11]) if len(item) > 11 and item[11] is not None else (hl * hf)
        renk = "#10b981" if hd >= 0 else "#ef4444"
        arti = "+" if hd > 0 else ""

        st.markdown(
            f'<div class="leader-card"><div style="display:flex;justify-content:space-between;align-items:center;"><span><b style="color:#94a3b8;">{idx}.</b> <b style="color:#38bdf8;font-size:15px;">#{hk}</b> &nbsp; <b style="color:#f8fafc;">{hf:.2f} TL</b></span><span style="color:{renk};font-weight:800;font-size:14px;">{arti}%{hd:.2f}</span></div><div style="font-size:12px;color:#94a3b8;margin-top:3px;">💰 Parasal İşlem Hacmi: <span style="color:#10b981;font-weight:700;">{hacim_formatla(ph)}</span></div></div>',
            unsafe_allow_html=True,
        )
        lb1, lb2, lb3 = st.columns([2, 1.5, 1])
        with lb1:
            if st.button(f"🔍 {hk} İncele", key=f"l_{tip_kod}_{hk}_{idx}", use_container_width=True):
                st.session_state.secili_veri = item[:11]
                st.rerun()
        with lb2:
            st.link_button("📊 AKD", TG_AKD_URL, use_container_width=True)
        with lb3:
            if st.button("⭐ Kaydet", key=f"lf_{tip_kod}_{hk}_{idx}", use_container_width=True):
                if hk not in st.session_state.takip_listesi:
                    st.session_state.takip_listesi.append(hk)
                    hafizayi_kaydet()
                    st.toast(f"⭐ #{hk} kalıcı olarak kaydedildi!")
                    st.rerun()
