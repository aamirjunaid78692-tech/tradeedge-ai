import os
import logging
import asyncio
from datetime import datetime
from typing import Optional, Dict, List
import aiohttp
import json
from supabase import create_client, Client
import anthropic
import base64

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
TRADINGVIEW_API_KEY = os.getenv("TRADINGVIEW_API_KEY")

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
claude_client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

logger = logging.getLogger(__name__)

class TradingViewConnector:
    """Connect to TradingView data feeds and charts"""
    
    # TradingView WebSocket endpoints
    TRADINGVIEW_WS_URL = "wss://data.tradingview.com/socket.io/?transport=websocket&EIO=4"
    
    # Supported instruments
    INSTRUMENTS = {
        "forex": ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "NZDUSD"],
        "crypto": ["BTCUSD", "ETHUSD", "BNBUSD", "SOLUSD", "XRPUSD"],
        "indices": ["QQQQQ", "SPX", "DXY", "VIX"],
        "stocks": ["AAPL", "NVDA", "TSLA", "MSFT", "AMZN"],
    }
    
    def __init__(self):
        self.session = None
        self.subscriptions = {}
    
    async def connect(self):
        """Connect to TradingView WebSocket"""
        try:
            self.session = aiohttp.ClientSession()
            logger.info("✅ TradingView connection ready")
        except Exception as e:
            logger.error(f"❌ Error connecting to TradingView: {str(e)}")
    
    async def fetch_chart_data(
        self,
        symbol: str,
        interval: str = "240",
        limit: int = 100
    ) -> Optional[Dict]:
        """Fetch OHLCV data from TradingView via Polygon.io"""
        try:
            url = "https://api.polygon.io/v2/aggs/ticker/{}/range/1/day".format(symbol.upper())
            
            params = {
                "timespan": interval,
                "adjusted": "true",
                "sort": "desc",
                "limit": limit,
                "apikey": os.getenv("POLYGON_API_KEY")
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        
                        ohlcv = []
                        for bar in data.get("results", []):
                            ohlcv.append({
                                "time": bar["t"],
                                "open": bar["o"],
                                "high": bar["h"],
                                "low": bar["l"],
                                "close": bar["c"],
                                "volume": bar.get("v", 0)
                            })
                        
                        return {
                            "symbol": symbol,
                            "interval": interval,
                            "data": ohlcv[::-1]
                        }
        except Exception as e:
            logger.error(f"Error fetching chart data for {symbol}: {str(e)}")
            return None
    
    async def get_technical_indicators(self, ohlcv: List[Dict]) -> Dict:
        """Calculate technical indicators from OHLCV data"""
        try:
            if not ohlcv or len(ohlcv) < 14:
                return {}
            
            closes = [candle["close"] for candle in ohlcv]
            highs = [candle["high"] for candle in ohlcv]
            lows = [candle["low"] for candle in ohlcv]
            volumes = [candle["volume"] for candle in ohlcv]
            
            rsi = self._calculate_rsi(closes, 14)
            macd, signal, histogram = self._calculate_macd(closes)
            bb_upper, bb_middle, bb_lower = self._calculate_bollinger_bands(closes, 20, 2)
            atr = self._calculate_atr(highs, lows, closes, 14)
            
            sma_volume = sum(volumes[-20:]) / 20 if len(volumes) >= 20 else sum(volumes) / len(volumes)
            
            indicators = {
                "rsi": rsi[-1] if rsi else None,
                "macd": {
                    "line": macd[-1] if macd else None,
                    "signal": signal[-1] if signal else None,
                    "histogram": histogram[-1] if histogram else None
                },
                "bollinger_bands": {
                    "upper": bb_upper[-1] if bb_upper else None,
                    "middle": bb_middle[-1] if bb_middle else None,
                    "lower": bb_lower[-1] if bb_lower else None
                },
                "atr": atr[-1] if atr else None,
                "volume_sma": sma_volume,
                "latest_volume": volumes[-1] if volumes else None
            }
            
            return indicators
        except Exception as e:
            logger.error(f"Error calculating indicators: {str(e)}")
            return {}
    
    @staticmethod
    def _calculate_rsi(closes: List[float], period: int = 14) -> List[float]:
        """Calculate RSI (Relative Strength Index)"""
        if len(closes) < period:
            return []
        
        rsi = []
        for i in range(len(closes)):
            if i < period:
                rsi.append(None)
                continue
            
            gains = losses = 0
            for j in range(i - period + 1, i + 1):
                change = closes[j] - closes[j - 1]
                if change > 0:
                    gains += change
                else:
                    losses += abs(change)
            
            avg_gain = gains / period
            avg_loss = losses / period
            
            if avg_loss == 0:
                rsi.append(100 if avg_gain > 0 else 50)
            else:
                rs = avg_gain / avg_loss
                rsi.append(100 - (100 / (1 + rs)))
        
        return rsi
    
    @staticmethod
    def _calculate_macd(closes: List[float], fast: int = 12, slow: int = 26, signal: int = 9):
        """Calculate MACD (Moving Average Convergence Divergence)"""
        if len(closes) < slow:
            return [], [], []
        
        ema_fast = TradingViewConnector._calculate_ema(closes, fast)
        ema_slow = TradingViewConnector._calculate_ema(closes, slow)
        
        macd_line = [f - s if f and s else None for f, s in zip(ema_fast, ema_slow)]
        signal_line = TradingViewConnector._calculate_ema(
            [m for m in macd_line if m is not None], signal
        )
        histogram = [m - s if m and s else None for m, s in zip(macd_line, signal_line)]
        
        return macd_line, signal_line, histogram
    
    @staticmethod
    def _calculate_ema(closes: List[float], period: int) -> List[float]:
        """Calculate Exponential Moving Average"""
        if len(closes) < period:
            return []
        
        multiplier = 2 / (period + 1)
        ema = [None] * (period - 1)
        ema.append(sum(closes[:period]) / period)
        
        for i in range(period, len(closes)):
            ema_value = closes[i] * multiplier + ema[-1] * (1 - multiplier)
            ema.append(ema_value)
        
        return ema
    
    @staticmethod
    def _calculate_bollinger_bands(closes: List[float], period: int = 20, std_dev: float = 2.0):
        """Calculate Bollinger Bands"""
        if len(closes) < period:
            return [], [], []
        
        import statistics
        
        bb_upper, bb_middle, bb_lower = [], [], []
        
        for i in range(len(closes)):
            if i < period - 1:
                bb_upper.append(None)
                bb_middle.append(None)
                bb_lower.append(None)
                continue
            
            sma = sum(closes[i - period + 1:i + 1]) / period
            variance = statistics.variance(closes[i - period + 1:i + 1])
            std = variance ** 0.5
            
            bb_middle.append(sma)
            bb_upper.append(sma + (std_dev * std))
            bb_lower.append(sma - (std_dev * std))
        
        return bb_upper, bb_middle, bb_lower
    
    @staticmethod
    def _calculate_atr(highs: List[float], lows: List[float], closes: List[float], period: int = 14) -> List[float]:
        """Calculate Average True Range"""
        if len(highs) < period:
            return []
        
        tr = []
        for i in range(len(highs)):
            if i == 0:
                tr.append(highs[i] - lows[i])
            else:
                tr.append(max(
                    highs[i] - lows[i],
                    abs(highs[i] - closes[i - 1]),
                    abs(lows[i] - closes[i - 1])
                ))
        
        atr = [None] * (period - 1)
        atr.append(sum(tr[:period]) / period)
        
        for i in range(period, len(tr)):
            atr_value = (atr[-1] * (period - 1) + tr[i]) / period
            atr.append(atr_value)
        
        return atr
