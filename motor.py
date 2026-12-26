import requests
import streamlit as st
import yfinance as yf
from ayarlar import STRATEJILER

TV_SCAN_URL = "".join(["https://", "scanner.", "tradingview.", "com/turkey/scan"])
TV_HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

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
def endeks_ve_viop_getir():
    hedefler = [
        ("BIST:XU100", "🏛️ BIST 100 ENDEKSİ"),
        ("BIST:XU030", "📊 BIST 30 ENDEKSİ"),
        ("BIST:XU030D1!", "⚡ VİOP 30 (YAKIN VADE)"),
    ]
    sorgu = {
        "symbols": {"tickers": [x[0] for x in hedefler], "query": {"types": []}},
        "columns": ["name", "close", "change", "Value.Traded", "volume"],
    }
    sonuc = {}
    try:
        r = requests.post(TV_SCAN_URL, json=sorgu, headers=TV_HEADERS, timeout=10)
        if r.status_code == 200:
            for item in r.json().get("data", []):
                sembol = item.get("s", "")
                d = item.get("d", [])
                if len(d) >= 5 and d[1] is not None:
                    sonuc[sembol] = {
                        "fiyat": float(d[1]),
                        "degisim": float(d[2] or 0.0),
                        "hacim_tl": float(d[3]) if d[3] is not None else 0.0,
                        "lot": float(d[4]) if d[4] is not None else 0.0,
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
        guclu.append("3 modülden aynı anda tam onay aldı")
    elif onay_sayisi == 2:
        puan += 10
        guclu.append("2 farklı tarama modülünün kesişiminde")

    if rel_hacim >= 2.5:
        puan += 12
        guclu.append(f"işlem hacmi ortalamasının {rel_hacim:.2f} katına çıkarak güçlü talep gördü")
    elif rel_hacim >= 1.5:
        puan += 7
        guclu.append(f"ortalamanın {rel_hacim:.2f} katı sağlıklı hacim artışı var")
    elif rel_hacim < 0.8:
        puan -= 6
        riskler.append(f"hacim ortalamasının altında ({rel_hacim:.2f}x)")

    if cmf >= 0.15:
        puan += 8
        guclu.append(f"para akışı (+{cmf:.2f}) net kurumsal alımı doğruluyor")
    elif cmf < -0.05:
        puan -= 8
        riskler.append(f"para akışı ({cmf:.2f}) negatif bölgede")

    if alici_orani >= 80:
        puan += 8
        guclu.append(f"gün içi fiyat aralığının %{alici_orani} seviyesinde alıcılı")
    elif alici_orani < 45:
        puan -= 10
        riskler.append(f"gün içi zirvesinden satış baskısı (%{alici_orani}) mevcut")

    if 52 <= rsi <= 70:
        puan += 6
        guclu.append(f"RSI ({rsi}) ideal yükseliş bölgesinde")
    elif rsi > 75:
        puan -= 7
        riskler.append(f"RSI ({rsi}) aşırı alım sınırında olduğu için düzeltme riski var")

    if fiyat > vwap:
        puan += 5
        guclu.append(f"fiyat maliyetinin ({vwap:.2f} TL) üzerinde tutunuyor")
    else:
        puan -= 7
        riskler.append(f"fiyat maliyetinin ({vwap:.2f} TL) altında baskı altında")

    puan = max(10, min(99, puan))
    durum = "🟢 ÇOK GÜÇLÜ İVME" if puan >= 80 else ("🟢 POZİTİF GÖRÜNÜM" if puan >= 65 else ("🟡 DİKKATLİ TAKİP" if puan >= 45 else "🔴 ZAYIF / SATIŞ BASKILI"))
    ozet = (", ".join(guclu).capitalize() + ".") if guclu else "Göstergeler dengeli seyrediyor."
    ek = (" ⚠️ Dikkat: " + "; ".join(riskler) + ".") if riskler else f" 🛡️ {vwap:.2f} TL maliyet üzerinde kalındıkça {stop:.2f} TL stop seviyesiyle pozitif yapı korunur."
    return puan, durum, ozet + ek
