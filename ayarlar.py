from datetime import timezone, timedelta

TR_SAAT = timezone(timedelta(hours=3))

ORTAK_BIST_FILTRE = [
    {"left": "exchange", "operation": "equal", "right": "BIST"},
    {"left": "type", "operation": "equal", "right": "stock"},
    {"left": "is_primary", "operation": "equal", "right": True},
]

STRATEJILER = {
    "1. BALİNA TAKİBİ": ORTAK_BIST_FILTRE + [
        {"left": "VWMA", "operation": "less", "right": "close"},
        {"left": "P.SAR", "operation": "less", "right": "close"},
        {"left": "VWAP", "operation": "less", "right": "close"},
        {"left": "relative_volume_10d_calc", "operation": "greater", "right": 1.5},
        {"left": "SMA50", "operation": "less", "right": "close"},
        {"left": "BB.upper", "operation": "crosses_below", "right": "close"},
        {"left": "ChaikinMoneyFlow", "operation": "greater", "right": 0.05},
        {"left": "MoneyFlow", "operation": "greater", "right": 70},
    ],
    "2. CMF TARAMASI": ORTAK_BIST_FILTRE + [
        {"left": "P.SAR|60", "operation": "less", "right": "close|60"},
        {"left": "ChaikinMoneyFlow", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|240", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|60", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|15", "operation": "greater", "right": 0.05},
        {"left": "MoneyFlow|240", "operation": "greater", "right": 50},
        {"left": "MoneyFlow|60", "operation": "greater", "right": 50},
        {"left": "MoneyFlow|15", "operation": "greater", "right": 50},
        {"left": "relative_volume_10d_calc", "operation": "greater", "right": 1.2},
        {"left": "VWAP", "operation": "less", "right": "close"},
    ],
    "3. CMF MFI": ORTAK_BIST_FILTRE + [
        {"left": "ChaikinMoneyFlow|240", "operation": "greater", "right": 0.05},
        {"left": "ChaikinMoneyFlow|60", "operation": "greater", "right": 0.05},
        {"left": "MoneyFlow|240", "operation": "greater", "right": 50},
        {"left": "MoneyFlow|60", "operation": "greater", "right": 50},
        {"left": "relative_volume_10d_calc", "operation": "greater", "right": 1.2},
        {"left": "VWAP", "operation": "less", "right": "close"},
        {"left": "P.SAR|60", "operation": "less", "right": "close|60"},
        {"left": "VWMA", "operation": "less", "right": "close"},
        {"left": "BB.upper", "operation": "crosses_below", "right": "close"},
    ],
}
