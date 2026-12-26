import unittest
import pandas as pd
import numpy as np

from macd_logic import EMA, calculate_macd, generate_signals, get_latest_signal
from backtest import backtest_signals, get_trade_history


class TestMacdLogic(unittest.TestCase):
    def test_empty_and_none_inputs(self):
        self.assertIsNone(calculate_macd(None))
        self.assertIsNone(calculate_macd(pd.DataFrame()))
        self.assertIsNone(generate_signals(None))
        self.assertIsNone(get_latest_signal(None))

    def test_macd_columns_and_identities(self):
        dates = pd.date_range("2026-01-01", periods=40, freq="D")
        closes = np.linspace(100.0, 140.0, 40)
        df = pd.DataFrame({"close": closes}, index=dates)
        res = calculate_macd(df)
        for col in ("ema_fast", "ema_slow", "macd", "signal", "hist", "zeroThreshold"):
            self.assertIn(col, res.columns)
        pd.testing.assert_series_equal(res["macd"], res["ema_fast"] - res["ema_slow"], check_names=False)
        pd.testing.assert_series_equal(res["hist"], res["macd"] - res["signal"], check_names=False)
        pd.testing.assert_series_equal(res["zeroThreshold"], 0.0005 * res["close"], check_names=False)

    def test_sideways_filter_returns_wait(self):
        dates = pd.date_range("2026-01-01", periods=30, freq="D")
        df = pd.DataFrame({"close": [100.0] * 30}, index=dates)
        res = generate_signals(calculate_macd(df))
        self.assertTrue((res["trade_signal"] == "WAIT").all())


class TestBacktest(unittest.TestCase):
    def test_no_signals_returns_zero_trades(self):
        dates = pd.date_range("2026-01-01", periods=5, freq="D")
        df = pd.DataFrame({"close": [100, 101, 102, 103, 104], "trade_signal": ["WAIT"] * 5}, index=dates)
        summary = backtest_signals(df)
        self.assertEqual(summary["total_trades"], 0)
        self.assertEqual(summary["win_rate"], 0)
        self.assertIsNone(get_trade_history(df))

    def test_buy_sell_pairing_and_pnl(self):
        dates = pd.date_range("2026-01-01", periods=4, freq="D")
        df = pd.DataFrame(
            {"close": [100.0, 120.0, 110.0, 105.0], "trade_signal": ["BUY", "SELL", "BUY", "SELL"]},
            index=dates,
        )
        summary = backtest_signals(df)
        self.assertEqual(summary["total_trades"], 2)
        self.assertEqual(summary["win_trades"], 1)
        self.assertEqual(summary["loss_trades"], 1)
        self.assertEqual(summary["win_rate"], 50.0)
        self.assertEqual(summary["total_profit_loss"], 15.0)
        self.assertEqual(summary["avg_profit_loss"], 7.5)

        history = get_trade_history(df)
        self.assertEqual(len(history), 2)
        self.assertEqual(history.iloc[0]["profit_loss_pct"], 20.0)


if __name__ == "__main__":
    unittest.main()
