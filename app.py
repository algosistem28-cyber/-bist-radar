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

if "takip_listesi" not in st.session_state:
    st.session_state.takip_listesi = ["ORZAX", "ISSEN", "DEVA", "THYAO", "ASELS"]
if "alarmlar" not in st.session_state:
    st.session_state.alarmlar = {}
if "islenen_komut_id" not in st.session_state:
    st.session_state.islenen_komut_id = ""
if "aktif_sayfa" not in st.session_state:
    st.session_state.aktif_sayfa = "🏠 Anasayfa"

qp = st.query_params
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
            st.toast(f"🗑️ #{sym} listeden kalıcı olarak çıkarıldı!")
    st.query_params.clear()

# 1. EN ÜSTTE BELİRGİN CANLI DİJİTAL SAAT + SAĞ KÖŞEDE ÇALIŞAN CANLI RADYO 7 + ANA EKRAN BUTONU
components.html(f"""
<script src="https://jsdelivr.net"></script>
<div style="background:linear-gradient(90deg, #081224 0%, #0d1f3d 100%); border:1px solid #1e3a5f; border-radius:12px; padding:8px 12px; display:flex; justify-content:space-between; align-items:center; font-family:sans-serif; color:#f8fafc; gap:6px;">
  <div style="display:flex; align-items:center; gap:7px; flex-wrap:wrap;">
    <span style="font-size:14px; font-weight:900; color:#38bdf8;">⚡ BIST AI</span>
    <span id="led_clock" style="font-family:'Courier New', monospace; font-size:16px; font-weight:900; color:#34d399; background:#040811; padding:3px 8px; border-radius:7px; border:1px solid #10b981;">00:00:00</span>
  </div>
  <div style="display:flex; align-items:center; gap:6px; flex-shrink:0;">
    <button id="r7_btn" onclick="toggleRadyo7()" style="background:#059669; color:#ffffff; border:none; border-radius:8px; padding:5px 10px; font-size:11.5px; font-weight:800; cursor:pointer;">📻 Radyo 7 ▶</button>
    <a href="{APP_FULL_URL}" target="_blank" style="background:#0284c7; color:#ffffff; text-decoration:none; border-radius:8px; padding:5px 9px; font-size:11.5px; font-weight:800;">📲 Ana Ekran</a>
  </div>
</div>
<audio id="r7_audio" playsinline></audio>
<script>
  function updateClock() {{
    const now = new Date();
    const t = now.toLocaleTimeString('tr-TR', {{ timeZone: 'Europe/Istanbul', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }});
    const el = document.getElementById('led_clock');
    if (el) el.textContent = t;
  }}
  setInterval(updateClock, 1000);
  updateClock();

  let isPlaying = false;
  let hlsInstance = null;
  function toggleRadyo7() {{
    const audio = document.getElementById('r7_audio');
    const btn = document.getElementById('r7_btn');
    const streamUrl = "{RADYO7_HTTPS_URL}";
    if (!isPlaying) {{
      if (typeof Hls !== 'undefined' && Hls.isSupported()) {{
        if (!hlsInstance) {{
          hlsInstance = new Hls();
          hlsInstance.loadSource(streamUrl);
          hlsInstance.attachMedia(audio);
        }}
        hlsInstance.on(Hls.Events.MANIFEST_PARSED, function() {{ audio.play(); }});
        audio.play().catch(() => {{}});
      }} else {{
        audio.src = streamUrl;
        audio.play().catch(() => {{}});
      }}
      isPlaying = true;
      btn.textContent = "📻 Radyo 7 ⏸";
      btn.style.background = "#dc2626";
    }} else {{
      audio.pause();
      isPlaying = false;
      btn.textContent = "📻 Radyo 7 ▶";
      btn.style.background = "#059669";
    }}
  }}
</script>
""", height=56)

# 2. GERİ DÖN & ANA EKRAN REHBERİ BARI
nav_b1, nav_b2, nav_b3 = st.columns([1.4, 1.5, 0.6])
with nav_b1:
    if st.session_state.aktif_sayfa != "🏠 Anasayfa":
        if st.button("⬅️ Geri Dön", use_container_width=True, type="primary"):
            st.session_state.aktif_sayfa = "🏠 Anasayfa"
            st.rerun()
    else:
        if st.button("🏠 Ana Sayfa", use_container_width=True):
            st.session_state.aktif_sayfa = "🏠 Anasayfa"
            st.rerun()
with nav_b2:
    if st.button("📲 Ana Ekrana Nasıl Eklenir?", use_container_width=True):
        st.session_state.ana_ekran_rehber = not st.session_state.get("ana_ekran_rehber", False)
with nav_b3:
    if st.button("🔄", use_container_width=True, help="Canlı Verileri Yenile"):
        st.cache_data.clear()
        st.rerun()

if st.session_state.get("ana_ekran_rehber", False):
    st.info(
        "📲 **Telefon Ana Ekranına Uygulama Gibi Ekleme:**\n"
        "1. Önce en üst sağdaki mavi **`📲 Ana Ekran`** butonuna basarak uygulamayı telefonunuzun kendi tarayıcısında (Chrome veya Safari) açın.\n"
        "2. **Android (Chrome):** Sağ üstteki **üç nokta (`⋮`)** ➔ **'Ana ekrana ekle'** seçeneğine dokunun.\n"
        "3. **iPhone (Safari):** Alt ortadaki **Paylaş (`⬆️`)** ➔ **'Ana Ekrana Ekle'** seçeneğine dokunun."
    )

simdi_tr = datetime.now(TR_SAAT)
saat_etiketi = simdi_tr.strftime("%H:%M:%S")
endeksler = endeks_ve_kur_getir()
tum_veriler, eslesme_sayaci = canli_tarama_yap()
takip_verileri = coklu_hisse_sorgula(st.session_state.takip_listesi)

# 3. AÇILIR CANLI ENDEKSLER KUTUSU (BIST 100 + BIST 30 + VİOP 30)
xu100 = endeksler.get("BIST:XU100", {"fiyat": 0.0, "degisim": 0.0, "hacim": "Veri Bekleniyor"})
xu100_renk = "#34d399" if xu100["degisim"] >= 0 else "#f87171"
xu100_arti = "+" if xu100["degisim"] > 0 else ""

alt_satirlar_html = ""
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
        alt_satirlar_html += f"""
        <div style="display:flex; justify-content:space-between; align-items:center; padding:8px 2px; border-top:1px solid #16243d;">
          <div style="display:flex; align-items:center; gap:9px;">
            <div class="vt-logo" style="width:28px; height:28px; font-size:9.5px; background:#122544;">{e_ad[:4]}</div>
            <div>
              <div style="font-weight:800; font-size:13px; color:#f8fafc;">{e_ad}</div>
              <div style="font-size:11px; color:#64748b;">{e_alt} • <span style="color:#38bdf8; font-weight:700;">{ev['hacim']}</span></div>
            </div>
          </div>
          <div style="text-align:right;">
            <span style="font-weight:800; font-size:13.5px; color:#f8fafc;">{f_fmt}</span>
            <span style="font-size:11.5px; font-weight:800; color:{er}; margin-left:6px;">{ea}{ev['degisim']:.2f}%</span>
          </div>
        </div>
        """

st.markdown(f"""
<details class="endeks-accordion">
  <summary>
    <div style="display:flex; align-items:center; gap:10px;">
      <div class="vt-logo" style="width:32px; height:32px; font-size:10px; background:#0f2942; border-color:#38bdf8;">BIST</div>
      <div>
        <div style="font-weight:800; font-size:14px; color:#f8fafc;">BIST 100 <span style="font-size:11px; color:#38bdf8;">▾ Tüm Endeksler</span></div>
        <div style="font-size:11px; color:#94a3b8;">💰 Hacim: <span style="color:#34d399; font-weight:800;">{xu100['hacim']}</span></div>
      </div>
    </div>
    <div style="text-align:right;">
      <div style="display:flex; align-items:center; justify-content:flex-end; gap:6px;">
        <span style="font-weight:800; font-size:15px; color:#f8fafc;">{xu100['fiyat']:,.1f}</span>
        <span class="badge-up" style="color:{xu100_renk};">{xu100_arti}{xu100['degisim']:.2f}%</span>
      </div>
      <div style="font-size:10.5px; color:#38bdf8; margin-top:2px;">Canlı Piyasa • 1sn</div>
    </div>
  </summary>
  <div style="margin-top:8px;">
    {alt_satirlar_html}
  </div>
</details>
""", unsafe_allow_html=True)

# 4. ARAMA KUTUSU & ALARMLARIM
ac1, ac2 = st.columns([3.2, 1.4])
with ac1:
    aranan = st.text_input("Hisse ara...", placeholder="🔍 Hisse ara ve AI Analiz aç (Örn: THYAO, ORZAX)...", label_visibility="collapsed")
with ac2:
    if st.button(f"🔔 Alarmlarım ({len(st.session_state.alarmlar)})", use_container_width=True):
        st.session_state.aktif_sayfa = "🔔 Alarmlarım"
        st.rerun()

if aranan.strip():
    bulunan = tek_hisse_sorgula(aranan)
    if bulunan:
        st.session_state.secili_veri = bulunan
        st.session_state.aktif_sayfa = "📊 Analiz Detay"

# 5. GEZİNME SEKMELERİ
nav_secenekler = ["🏠 Anasayfa", "🐋 Taramalarım", "🏆 Liderler 30", "🔔 Alarmlarım"]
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

    ucuncu_buton = (
        f'<a href="?sw_act=cikar&sw_sym={hisse}&sw_ts={ts_now}" target="_self" class="sw-btn sw-del"><span>🗑️</span><span>Sil</span></a>'
        if silinebilir_favori
        else f'<a href="?sw_act=ekle&sw_sym={hisse}&sw_ts={ts_now}" target="_self" class="sw-btn sw-fav"><span>⭐</span><span>Ekle</span></a>'
    )

    st.markdown(f"""
    <div class="swipe-container">
      <div class="swipe-main">
        <a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}" target="_self" style="display:flex; align-items:center; gap:10px; text-decoration:none; overflow:hidden; flex:1;">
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
        <a href="?sw_act=analiz&sw_sym={hisse}&sw_ts={ts_now}" target="_self" class="sw-btn sw-analiz"><span>🤖</span><span>Analiz</span></a>
        <a href="?sw_act=alarm&sw_sym={hisse}&sw_ts={ts_now}" target="_self" class="sw-btn sw-alarm"><span>🔔</span><span>Alarm</span></a>
        {ucuncu_buton}
      </div>
    </div>
    """, unsafe_allow_html=True)

# SAYFA: ÖZEL DETAYLI AI ANALİZ & GRAFİK SAYFASI (ÜSTTE GERİ BUTONLU)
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
                st.toast(f"⭐ #{s_hisse} Favorilere eklendi!")
    with ab2:
        if st.button(f"🔔 {h1:.2f} ₺ Hedef Alarmı Kur", use_container_width=True):
            st.session_state.alarmlar[s_hisse] = h1
            st.toast(f"🔔 #{s_hisse} için {h1:.2f} ₺ alarmı kuruldu!")

    g_periyot = st.radio("Periyot:", ["1mo", "3mo", "6mo", "1y"], index=1, horizontal=True, label_visibility="collapsed")
    fig = hisse_mum_grafigi_ciz(s_hisse, g_periyot)
    if fig:
        st.plotly_chart(fig, use_container_width=True)

# SAYFA 1: ANASAYFA
elif secilen_sayfa == "🏠 Anasayfa":
    st.markdown(f'<div style="display:flex; justify-content:space-between; align-items:center; margin:4px 2px 6px 2px;"><span style="font-size:15px; font-weight:800; color:#f8fafc;">⭐ Favorites <span style="color:#38bdf8; font-size:12px;">({len(takip_verileri)})</span></span><span style="font-size:11px; color:#64748b;">👈 Analiz / Sil için sola kaydırın</span></div>', unsafe_allow_html=True)
    if not takip_verileri:
        st.info("Favori listeniz boş. Yukarıdaki arama kutusundan hisse ekleyebilirsiniz.")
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
                st.rerun()
