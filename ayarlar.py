import pytz

TR_SAAT = pytz.timezone("Europe/Istanbul")

STRATEJILER = {
    "🐋 1. BALİNA TAKİBİ": [
        {"left": "exchange", "operation": "equal", "right": "BIST"},
        {"left": "type", "operation": "equal", "right": "stock"},
        {"left": "close", "operation": "greater", "right": "SMA50"},
        {"left": "relative_volume_10d_calc", "operation": "greater", "right": 1.5},
        {"left": "ChaikinMoneyFlow", "operation": "greater", "right": 0.05},
        {"left": "MoneyFlow", "operation": "greater", "right": 50},
        {"left": "close", "operation": "greater", "right": "VWMA"},
        {"left": "close", "operation": "greater", "right": "VWAP"},
    ],
    "💎 2. BIST ÖZEL TARAMA": [
        {"left": "exchange", "operation": "equal", "right": "BIST"},
        {"left": "type", "operation": "equal", "right": "stock"},
        {"left": "ChaikinMoneyFlow", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|240", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|60", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|15", "operation": "greater", "right": 0.05},
        {"left": "MoneyFlow", "operation": "greater", "right": 50},
        {"left": "MoneyFlow|240", "operation": "greater", "right": 50},
        {"left": "MoneyFlow|60", "operation": "greater", "right": 50},
        {"left": "MoneyFlow|15", "operation": "greater", "right": 50},
        {"left": "relative_volume_10d_calc", "operation": "greater", "right": 1.2},
        {"left": "close", "operation": "greater", "right": "VWAP"},
        {"left": "close", "operation": "greater", "right": "P.SAR|1W"},
    ],
    "🔥 3. B HERŞEY": [
        {"left": "exchange", "operation": "equal", "right": "BIST"},
        {"left": "type", "operation": "equal", "right": "stock"},
        {"left": "relative_volume_10d_calc", "operation": "greater", "right": 1.5},
        {"left": "close", "operation": "greater", "right": "SMA50"},
        {"left": "close", "operation": "greater", "right": "VWMA"},
        {"left": "close", "operation": "greater", "right": "VWAP"},
        {"left": "close", "operation": "crosses_above", "right": "BB.upper"},
        {"left": "close", "operation": "greater", "right": "P.SAR"},
        {"left": "ChaikinMoneyFlow", "operation": "greater", "right": 0.05},
        {"left": "MoneyFlow", "operation": "greater", "right": 70},
    ],
}

STRATEJI_ACIKLAMALARI = {
    "🐋 1. BALİNA TAKİBİ": "50 günlük Bollinger üst bandını hacimli yukarı kıran ve kurumsal para girişi alan güçlü hisseler.",
    "💎 2. BIST ÖZEL TARAMA": "15dk, 60dk, 240dk ve Günlük zaman dilimlerinde eşzamanlı para girişi (CMF & MFI) onaylı hisseler.",
    "🔥 3. B HERŞEY": "20 günlük Bollinger üst bandını yukarı kesen, SAR ve ortalamalar üzerinde güçlü momentum hisseleri.",
}
