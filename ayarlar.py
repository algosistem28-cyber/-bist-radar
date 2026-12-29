from datetime import timezone, timedelta

TR_SAAT = timezone(timedelta(hours=3))

FACADE_STRATEJILER = {
    "1. BALİNA TAKİBİ": [
        {"left": {"column": {"id": "VolumeWeightedMovingAverage", "params": {"length": "20", "resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "Psar", "params": {"resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "VolumeWeightedAveragePrice", "params": {"resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "RelativeVolume", "params": {"resolution": "TimeResolution1D"}}}, "right": {"value": 1.5}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "SimpleMovingAverage", "params": {"length": "50", "resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "Price", "params": {}}}, "right": {"column": {"id": "BollingerBands", "params": {"plot": "BollingerBands:Upper", "length": "20", "resolution": "TimeResolution1D"}}}, "operation": {"type": "crossesUp"}, "target": "BollingerBands", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution1D"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution1D"}}}, "right": {"value": 70}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
    ],
    "2. CMF TARAMASI": [
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution15"}}}, "right": {"value": 50}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "VolumeWeightedAveragePrice", "params": {"resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution240"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "RelativeVolume", "params": {"resolution": "TimeResolution1D"}}}, "right": {"value": 1.2}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution15"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution1D"}}}, "right": {"value": 50}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution60"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution240"}}}, "right": {"value": 50}, "operation": {"type": "aboveOrEqual"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution60"}}}, "right": {"value": 50}, "operation": {"type": "aboveOrEqual"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution1D"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "Psar", "params": {"resolution": "TimeResolution1W"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
    ],
    "3. CMF MFI": [
        {"left": {"column": {"id": "Price", "params": {}}}, "right": {"column": {"id": "BollingerBands", "params": {"plot": "BollingerBands:Upper", "length": "20", "resolution": "TimeResolution1D"}}}, "operation": {"type": "crossesUp"}, "target": "BollingerBands", "type": "Condition"},
        {"left": {"column": {"id": "VolumeWeightedMovingAverage", "params": {"length": "20", "resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "Psar", "params": {"resolution": "TimeResolution1W"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution240"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "VolumeWeightedAveragePrice", "params": {"resolution": "TimeResolution1D"}}}, "right": {"column": {"id": "Price", "params": {}}}, "operation": {"type": "below"}, "target": "Price", "type": "Condition"},
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution60"}}}, "right": {"value": 50}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "RelativeVolume", "params": {"resolution": "TimeResolution1D"}}}, "right": {"value": 1.2}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "MoneyFlow", "params": {"length": "14", "resolution": "TimeResolution240"}}}, "right": {"value": 50}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
        {"left": {"column": {"id": "ChaikinMoneyFlow", "params": {"length": "20", "resolution": "TimeResolution60"}}}, "right": {"value": 0.05}, "operation": {"type": "above"}, "target": "value", "type": "Condition"},
    ],
}

STRATEJILER = FACADE_STRATEJILER
