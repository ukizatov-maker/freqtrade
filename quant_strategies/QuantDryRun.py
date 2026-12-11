from freqtrade.strategy import IStrategy
from pandas import DataFrame
import talib.abstract as ta

class QuantDryRun(IStrategy):
    INTERFACE_VERSION = 3
    can_short = True
    timeframe = "5m"
    startup_candle_count = 100
    minimal_roi = {"0": 0.03}
    stoploss = -0.015
    def populate_indicators(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe["fast"] = ta.EMA(dataframe, timeperiod=20)
        dataframe["slow"] = ta.EMA(dataframe, timeperiod=50)
        dataframe["rsi"] = ta.RSI(dataframe)
        return dataframe
    def populate_entry_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        f, s = dataframe["fast"], dataframe["slow"]
        dataframe.loc[(f > s) & (f.shift(1) <= s.shift(1)) & (dataframe["rsi"] < 70) & (dataframe["volume"] > 0), "enter_long"] = 1
        dataframe.loc[(f < s) & (f.shift(1) >= s.shift(1)) & (dataframe["rsi"] > 30) & (dataframe["volume"] > 0), "enter_short"] = 1
        return dataframe
    def populate_exit_trend(self, dataframe: DataFrame, metadata: dict) -> DataFrame:
        dataframe.loc[(dataframe["fast"] < dataframe["slow"]) & (dataframe["volume"] > 0), "exit_long"] = 1
        dataframe.loc[(dataframe["fast"] > dataframe["slow"]) & (dataframe["volume"] > 0), "exit_short"] = 1
        return dataframe
