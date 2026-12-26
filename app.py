from datetime import datetime
import streamlit as st
import streamlit.components.v1 as components
from ayarlar import STRATEJILER, STRATEJI_ACIKLAMALARI, TR_SAAT
from motor import (
    canli_tarama_yap,
    endeks_ve_viop_getir,
    hacim_formatla,
    lot_formatla,
    piyasa_liderlerini_getir,
    tek_hisse_sorgula,
    yapay_zeka_analizi_uret,
)

st.set_page_config(
    page_title="BIST AI Radar | Ücretsiz Topluluk Terminali",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
.stApp { background-color: #0b0f19; color: #e2e8f0; }
.header-box { background: linear-gradient(90deg, #111827 0%, #1e293b 100%); border: 1px solid #334155; border-radius: 12px; padding: 16px 22px; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; }
.index-card { background: #111827; border: 1px solid #283548; border-radius: 10px; padding: 12px 16px; margin-bottom: 14px; }
.stock-card { background-color: #111827; border: 1px solid #1f2937; border-left: 4px solid #10b981; border-radius: 10px; padding: 16px; margin-bottom: 12px; }
.leader-card { background-color: #111827; border: 1px solid #1f2937; border-radius: 8px; padding: 10px 14px; margin-bottom: 8px; }
.ai-box { background: #0f172a; border: 1px solid #3b82f6; border-left: 5px solid #3b82f6; border-radius: 10px; padding: 16px; margin-bottom: 14px; }
.green-highlight { color: #10b981; font-weight: 800; }
.red-highlight { color: #ef4444; font-weight: 800; }
.metric-pill { background-color: #1e293b; padding: 4px 10px; border-radius: 6px; font-size: 13px; color: #cbd5e1; display: inline-block; margin: 4px 6px 0 0; }
</style>
""", unsafe_allow_html=True)

def orijinal_tradingview_grafik_goster(sembol):
    widget_html = f"""
    <div style="height:460px;width:100%">
      <div id="tv_chart" style="height:460px;width:100%"></div>
      <script src="https://tradingview.com"></script>
      <script>
      new TradingView.widget({{
        "autosize": true, "symbol": "BIST:{sembol}", "interval": "60",
        "timezone": "Europe/Istanbul", "theme": "dark", "style": "1",
        "locale": "tr", "toolbar_bg": "#0b0f19", "enable_publishing": false,
        "allow_symbol_change": true,
        "studies": ["BB@tv-basicstudies", "VWAP@tv-basicstudies", "RSI@tv-basicstudies"],
        "container_id": "tv_chart"
      }});
      </script>
    </div>
    """
    components.html(widget_html, height=470)

simdi_tr = datetime.now(TR_SAAT)
seans_acik = simdi_tr.weekday() < 5 and ((simdi_tr.hour == 10 and simdi_tr.minute >= 0) or (11 <= simdi_tr.hour <= 17) or (simdi_tr.hour == 18 and simdi_tr.minute <= 10))
durum_etiket = "🟢 PİYASA AÇIK (CANLI)" if seans_acik else "🟡 SEANS DIŞI (SON KAPANIŞ)"

col_h1, col_h2 = st.columns([4, 1])
with col_h1:
    st.markdown(f"""
    <div class="header-box">
        <div>
            <h2 style="margin:0; color:#f8fafc;">⚡ BIST AI RADAR TERMİNALİ</h2>
            <span style="color:#94a3b8; font-size:14px;">Herkese Açık Ücretsiz 3'lü Tarama • AI Analiz & Midas Risk Hesaplayıcı</span>
        </div>
        <div style="text-align:right;">
            <div style="font-weight:700; color:#10b981;">{durum_etiket}</div>
            <div style="color:#94a3b8; font-size:13px;">🕒 {simdi_tr.strftime('%d.%m.%Y %H:%M:%S')} TR</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
with col_h2:
    if st.button("🔄 YENİLE", use_container_width=True, type="primary"):
        st.cache_data.clear()
        st.rerun()

# Üst BIST 100 / BIST 30 / VİOP 30 Şeridi
hedef_endeksler, endeks_verileri = endeks_ve_viop_getir()
e_cols = st.columns(3)
for idx, (sembol_kod, baslik_adi) in enumerate(hedef_endeksler):
    veri = endeks_verileri.get(sembol_kod)
    with e_cols[idx]:
        if veri:
            renk = "#10b981" if veri["degisim"] >= 0 else "#ef4444"
            arti = "+" if veri["degisim"] > 0 else ""
            hacim_yazi = f"💰 Hacim: <b style='color:#10b981;'>{hacim_formatla(veri['hacim_tl'])}</b>" if veri["hacim_tl"] > 0 else f"📦 Kontrat: <b>{lot_formatla(veri['lot'])}</b>"
            st.markdown(f"""
            <div class="index-card">
                <div style="font-size:13px; color:#94a3b8; font-weight:700;">{baslik_adi}</div>
                <div style="display:flex; justify-content:space-between; align-items:baseline; margin-top:4px;">
                    <span style="font-size:21px; font-weight:800; color:#f8fafc;">{veri['fiyat']:,.2f}</span>
                    <span style="font-size:15px; font-weight:800; color:{renk};">{arti}%{veri['degisim']:.2f}</span>
                </div>
                <div style="margin-top:4px; font-size:12px; color:#cbd5e1;">{hacim_yazi}</div>
            </div>
            """, unsafe_allow_html=True)

# AI Hisse Sorgula Kutusu
s_col1, s_col2 = st.columns([3.5, 1])
with s_col1:
    aranan = st.text_input("AI Hisse Sorgula", placeholder="İstediğiniz BIST hissesini yazın (Örn: THYAO, ASELS, SASA, ORZAX)...", label_visibility="collapsed")
with s_col2:
    if st.button("🤖 AI ANALİZ ET", use_container_width=True) and aranan.strip():
        bulunan = tek_hisse_sorgula(aranan)
        if bulunan:
            st.session_state.secili_veri = bulunan
        else:
            st.warning(f"⚠️ '{aranan.upper()}' BIST'te bulunamadı.")

tum_veriler, eslesme_sayaci = canli_tarama_yap()

secilen_strateji = st.radio("Tarama Modülü Seçin:", list(STRATEJILER.keys()), horizontal=True)
st.caption(f"ℹ️ **{secilen_strateji}:** {STRATEJI_ACIKLAMALARI.get(secilen_strateji, '')}")

aktif_liste = tum_veriler.get(secilen_strateji, [])
if "secili_veri" not in st.session_state:
    st.session_state.secili_veri = aktif_liste[0] if aktif_liste else tek_hisse_sorgula("THYAO")

sol_panel, sag_panel = st.columns([1.1, 1.4])

with sol_panel:
    st.subheader(f"📋 Yakalanan Hisseler ({len(aktif_liste)})")
    if not aktif_liste:
        st.info("Bu modülde şu an kriterleri sağlayan hisse bulunmuyor. Üstten hisse sorgulayabilir veya alttaki 30'lu listelere bakabilirsiniz.")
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

            st.markdown(f"""
            <div class="stock-card">
                <div style="display:flex; justify-content:space-between; align-items:center;">
                    <div>
                        <span style="font-size:20px; font-weight:800; color:#10b981;">#{hisse}</span>
                        <span style="font-size:18px; font-weight:700; margin-left:8px;">{fiyat:.2f} TL</span>
                    </div>
                    <span class="green-highlight">+%{degisim:.2f}</span>
                </div>
                <div style="margin-top:6px;">
                    <span class="metric-pill">🤖 AI: <b>{ai_puan}/100</b></span>
                    <span class="metric-pill">⚖️ Alıcı: <b>%{alici}</b></span>
                    <span class="metric-pill">🧭 VWAP: <b>{vwap:.2f}</b></span>
                    <span class="metric-pill">🛑 STOP: <span class="red-highlight">{stop:.2f}</span></span>
                </div>
                <div style="margin-top:6px; font-size:13px;">
                    📊 Hacim: <span class="green-highlight">{hacim_formatla(lot * fiyat)}</span> • <span class="green-highlight">{lot_formatla(lot)}</span> • <b>{rel_hacim:.2f}X</b>
                </div>
            </div>
            """, unsafe_allow_html=True)
            b1, b2 = st.columns(2)
            with b1:
                if st.button(f"🤖 {hisse} Analiz & Grafik", key=f"btn_{secilen_strateji}_{hisse}", use_container_width=True):
                    st.session_state.secili_veri = d
            with b2:
                st.link_button(f"📊 {hisse} Derinlik/AKD", "https://t.me", use_container_width=True)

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

        st.markdown(f"""
        <div class="ai-box">
            <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
                <span style="font-size:17px; font-weight:800; color:#60a5fa;">🤖 AI TEKNİK DEĞERLENDİRME (#{s_hisse} • {s_fiyat:.2f} TL)</span>
                <span style="background:#1e3a8a; color:#93c5fd; padding:4px 10px; border-radius:8px; font-weight:800;">SKOR: {ai_puan}/100</span>
            </div>
            <div style="font-weight:700; margin-bottom:4px;">{ai_durum} | Hacim: <span style="color:#10b981;">{hacim_formatla(s_lot * s_fiyat)}</span></div>
            <div style="font-size:14px; color:#cbd5e1;">{ai_yorum}</div>
        </div>
        """, unsafe_allow_html=True)

        orijinal_tradingview_grafik_goster(s_hisse)

        # Midas Hızlı Lot & Risk Hesaplayıcı
        with st.expander(f"🟣 Midas Hızlı İşlem & Risk Hesaplayıcı (#{s_hisse})", expanded=True):
            m_col1, m_col2, m_col3 = st.columns([1.2, 1.2, 1])
            with m_col1:
                butce = st.number_input("Yatırım Tutarı (TL):", min_value=100, value=10000, step=500)
            with m_col2:
                alinacak_lot = int(butce // s_fiyat) if s_fiyat > 0 else 0
                hisse_basi_risk = max(0.0, s_fiyat - s_stop)
                toplam_risk = round(alinacak_lot * hisse_basi_risk, 2)
                st.markdown(f"**Alınacak Adet:** `{alinacak_lot} Lot` &nbsp;|&nbsp; **Stop Riski:** `-{toplam_risk:.2f} TL`")
            with m_col3:
                st.link_button("🟣 Midas'a Geç", "https://getmidas.com", use_container_width=True)

# Alt 30'lu Piyasa Liderleri
st.markdown("---")
st.subheader("📊 BIST Gün İçi Piyasa Liderleri (İlk 30 Hisse • Parasal İşlem Hacimli)")
yukselenler, dusenler, hacimliler = piyasa_liderlerini_getir()
c1, c2, c3 = st.columns(3)

def lider_ciz(kolon, baslik, liste, tip):
    with kolon:
        st.markdown(f"#### {baslik}")
        with st.container(height=550):
            for idx, item in enumerate(liste, start=1):
                hk = str(item[0]).strip().upper()
                hf = float(item[1] or 0.0)
                hd = float(item[2] or 0.0)
                hl = float(item[6] or 0.0)
                ph = float(item[11]) if len(item) > 11 and item[11] is not None else (hl * hf)
                renk = "#10b981" if hd >= 0 else "#ef4444"
                arti = "+" if hd > 0 else ""
                st.markdown(f"""
                <div class="leader-card">
                    <div style="display:flex; justify-content:space-between;">
                        <span><b>{idx}.</b> <b style="color:#38bdf8;">#{hk}</b> {hf:.2f} TL</span>
                        <span style="color:{renk}; font-weight:800;">{arti}%{hd:.2f}</span>
                    </div>
                    <div style="font-size:12px; color:#94a3b8; margin-top:4px;">
                        💰 İşlem Hacmi: <span style="color:#10b981; font-weight:700;">{hacim_formatla(ph)}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                if st.button(f"🔍 {hk} İncele", key=f"l_{tip}_{hk}_{idx}", use_container_width=True):
                    st.session_state.secili_veri = item[:11]
                    st.rerun()

lider_ciz(c1, "🚀 En Çok Yükselen 30", yukselenler, "y")
lider_ciz(c2, "🔻 En Çok Düşen 30", dusenler, "d")
lider_ciz(c3, "💰 En Çok Hacimli 30", hacimliler, "h")
