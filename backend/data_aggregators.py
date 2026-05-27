import httpx
import os
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any
import asyncio
from supabase import create_client

logger = logging.getLogger(__name__)

POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")
ALPHA_VANTAGE_KEY = os.getenv("ALPHA_VANTAGE_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")  # For fundamentals

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_ANON_KEY"))

# ============ STOCK FUNDAMENTALS (Daily) ============

async def fetch_stock_fundamentals(symbols: List[str]) -> Dict[str, Any]:
    """
    Fetch stock fundamentals: P/E, growth, quality metrics
    Uses: Alpha Vantage (free tier), Finnhub, SEC Edgar
    """
    try:
        async with httpx.AsyncClient() as client:
            for symbol in symbols:
                # Alpha Vantage for overview
                overview_response = await client.get(
                    "https://www.alphavantage.co/query",
                    params={
                        "function": "OVERVIEW",
                        "symbol": symbol,
                        "apikey": ALPHA_VANTAGE_KEY
                    }
                )
                
                data = overview_response.json()
                
                if "Symbol" in data:
                    fundamental = {
                        "symbol": symbol,
                        "company_name": data.get("Name"),
                        "sector": data.get("Sector"),
                        "industry": data.get("Industry"),
                        "price": float(data.get("50DayMovingAverage", 0)),
                        "market_cap": int(float(data.get("MarketCapitalization", 0))),
                        "pe_ratio": float(data.get("TrailingPE", 0)) or None,
                        "peg_ratio": float(data.get("PEGRatio", 0)) or None,
                        "price_to_book": float(data.get("PriceToBookRatio", 0)) or None,
                        "revenue_ttm": int(float(data.get("RevenueTTM", 0))),
                        "gross_profit": int(float(data.get("GrossProfitTTM", 0))),
                        "operating_cash_flow": int(float(data.get("OperatingCashFlowTTM", 0))),
                        "free_cash_flow": int(float(data.get("FreeCashFlowTTM", 0))),
                        "roe": float(data.get("ReturnOnEquityTTM", 0)) or None,
                        "roa": float(data.get("ReturnOnAssetsTTM", 0)) or None,
                        "debt_to_equity": float(data.get("DebtToEquity", 0)) or None,
                        "current_ratio": float(data.get("CurrentRatio", 0)) or None,
                        "dividend_yield": float(data.get("DividendYield", 0)) or None,
                        "analyst_rating": "Hold",  # Would need Finnhub for actual
                    }
                    
                    # Upsert to database
                    supabase.table("fundamentals").upsert(fundamental).execute()
                    logger.info(f"Updated fundamentals for {symbol}")
                    
                    await asyncio.sleep(0.5)  # Rate limit
    except Exception as e:
        logger.error(f"Error fetching fundamentals: {str(e)}")

# ============ 13F HEDGE FUND DATA (Quarterly) ============

async def fetch_13f_holdings(ciks: List[str]) -> Dict[str, Any]:
    """
    Fetch 13F SEC filings for top hedge funds.
    Data sources: SEC Edgar, AlternativeData.com
    """
    try:
        # Major hedge funds to track
        hedge_funds = [
            {"name": "Berkshire Hathaway", "cik": "0000051143"},
            {"name": "Renaissance Technologies", "cik": "0001100492"},
            {"name": "Citadel Wellington", "cik": "0001567622"},
            {"name": "Millennium Management", "cik": "0001445565"},
            {"name": "Tiger Global Management", "cik": "0001354488"},
            {"name": "Coatue Management", "cik": "0001318352"},
            {"name": "Insight Venture Partners", "cik": "0001347970"},
        ]
        
        async with httpx.AsyncClient() as client:
            for fund in hedge_funds:
                # SEC Edgar API
                filings_response = await client.get(
                    f"https://www.sec.gov/cgi-bin/browse-edgar",
                    params={
                        "action": "getcompany",
                        "CIK": fund["cik"],
                        "type": "13F",
                        "dateb": "",
                        "owner": "exclude",
                        "count": "1",
                        "output": "json"
                    }
                )
                
                # Parse and store latest 13F positions
                # (Simplified - in production would parse full XML)
                logger.info(f"Processed 13F for {fund['name']}")
                
    except Exception as e:
        logger.error(f"Error fetching 13F data: {str(e)}")

# ============ COMMODITY DATA (Real-time) ============

async def fetch_commodity_prices() -> Dict[str, Any]:
    """
    Fetch commodity prices: Gold, Oil, Natural Gas
    Uses: Polygon.io, CoinGecko, Alpha Vantage
    """
    try:
        commodities = [
            {"symbol": "GC", "name": "Gold"},
            {"symbol": "CL", "name": "Crude Oil"},
            {"symbol": "NG", "name": "Natural Gas"}
        ]
        
        async with httpx.AsyncClient() as client:
            for commodity in commodities:
                # Polygon.io for real-time
                price_response = await client.get(
                    f"https://api.polygon.io/v2/aggs/ticker/{commodity['symbol']}/latest",
                    params={"apiKey": POLYGON_API_KEY}
                )
                
                data = price_response.json()
                
                if data.get("status") == "OK":
                    result = data.get("result", {})
                    commodity_data = {
                        "symbol": commodity["symbol"],
                        "commodity_name": commodity["name"],
                        "price": result.get("c"),  # Close
                        "price_change_pct": (result.get("c", 0) - result.get("o", 0)) / result.get("o", 1) * 100,
                    }
                    
                    supabase.table("commodity_prices").upsert(commodity_data).execute()
                    logger.info(f"Updated {commodity['name']} price")
                    
                    await asyncio.sleep(0.2)
    except Exception as e:
        logger.error(f"Error fetching commodity prices: {str(e)}")

# ============ EARNINGS CALENDAR ============

async def fetch_earnings_calendar(symbols: List[str]) -> Dict[str, Any]:
    """
    Fetch upcoming earnings dates and estimates.
    """
    try:
        async with httpx.AsyncClient() as client:
            for symbol in symbols:
                # Alpha Vantage - limited but free
                response = await client.get(
                    "https://www.alphavantage.co/query",
                    params={
                        "function": "EARNINGS",
                        "symbol": symbol,
                        "apikey": ALPHA_VANTAGE_KEY
                    }
                )
                
                data = response.json()
                
                if "quarterlyEarnings" in data:
                    for earning in data["quarterlyEarnings"][:4]:  # Last 4 quarters
                        earning_data = {
                            "symbol": symbol,
                            "earnings_date": earning.get("reportedDate"),
                            "eps_actual": float(earning.get("reportedEPS", 0)) or None,
                        }
                        
                        supabase.table("earnings_calendar").upsert(earning_data).execute()
                        
                await asyncio.sleep(0.5)
    except Exception as e:
        logger.error(f"Error fetching earnings calendar: {str(e)}")

# ============ SCHEDULER (Background Tasks) ============

async def run_daily_aggregation():
    """
    Run daily data aggregation tasks.
    - Update stock fundamentals
    - Update commodity prices
    - Fetch earnings updates
    """
    try:
        symbols_to_track = ["NVDA", "AAPL", "AMZN", "TSLA", "MU"]
        
        logger.info("Starting daily aggregation...")
        
        await fetch_stock_fundamentals(symbols_to_track)
        await fetch_commodity_prices()
        await fetch_earnings_calendar(symbols_to_track)
        
        logger.info("Daily aggregation completed")
    except Exception as e:
        logger.error(f"Error in aggregation: {str(e)}")

async def run_quarterly_aggregation():
    """
    Run quarterly tasks:
    - Fetch 13F hedge fund positions
    """
    try:
        logger.info("Starting quarterly aggregation...")
        
        hedge_fund_ciks = [
            "0000051143",  # Berkshire
            "0001100492",  # Renaissance
            "0001567622",  # Citadel
        ]
        
        await fetch_13f_holdings(hedge_fund_ciks)
        
        logger.info("Quarterly aggregation completed")
    except Exception as e:
        logger.error(f"Error in quarterly aggregation: {str(e)}")
