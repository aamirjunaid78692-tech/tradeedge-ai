from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from datetime import datetime, timedelta
from typing import Optional, List
from pydantic import BaseModel
from supabase import create_client
import os
import logging
from . import ai_analysis

router = APIRouter(prefix="/api/investing", tags=["investing"])
supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_ANON_KEY"))
logger = logging.getLogger(__name__)

class InvestmentIdea(BaseModel):
    symbol: str
    asset_type: str  # 'stock', 'etf', 'crypto'
    thesis: str  # Why buying this
    conviction_level: int  # 1-10
    investment_horizon: str  # '6 months', '1 year', '3 years', '5+ years'
    entry_price: float
    target_price_1yr: float
    target_price_3yr: Optional[float] = None
    stop_loss: float
    initial_allocation: float  # % of portfolio

class CommodityAlert(BaseModel):
    commodity_symbol: str  # 'GC', 'CL', 'NG'
    alert_type: str  # 'price_level', 'breakout', 'divergence', 'supply_shock'
    trigger_condition: dict  # {price_above: 1950}

# ============ STOCK/ETF ANALYSIS ============

@router.get("/stocks/{symbol}/fundamentals")
async def get_stock_fundamentals(symbol: str, token: str = None):
    """
    Get comprehensive fundamental analysis for a stock.
    Includes: Valuation, growth, quality, analyst consensus.
    """
    try:
        # Fetch fundamentals from database
        fundamentals_data = supabase.table("fundamentals")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .single()\
            .execute()
        
        if not fundamentals_data.data:
            return {"status": "error", "message": f"No data for {symbol}"}
        
        fundamentals = fundamentals_data.data
        
        # Check cache first
        cache = supabase.table("investment_analysis_cache")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .eq("analysis_type", "fundamental")\
            .execute()
        
        if cache.data and cache.data[0].get("expires_at") > datetime.utcnow().isoformat():
            return {
                "status": "success",
                "symbol": symbol,
                "fundamentals": fundamentals,
                "analysis": cache.data[0]
            }
        
        # Generate new analysis
        analysis = ai_analysis.analyze_fundamentals(symbol, fundamentals)
        
        # Cache it
        supabase.table("investment_analysis_cache").insert({
            "symbol": symbol.upper(),
            "analysis_type": "fundamental",
            "analysis_text": str(analysis),
            "investment_rating": analysis.get("analysis", {}).get("rating", "Hold"),
            "confidence_score": analysis.get("analysis", {}).get("conviction_score", 0.5),
            "expires_at": (datetime.utcnow() + timedelta(days=1)).isoformat()
        }).execute()
        
        return {
            "status": "success",
            "symbol": symbol,
            "fundamentals": fundamentals,
            "analysis": analysis
        }
    except Exception as e:
        logger.error(f"Error fetching fundamentals: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/stocks/{symbol}/hedge-funds")
async def get_hedge_fund_positions(symbol: str, token: str = None):
    """
    Get 13F hedge fund positions for a stock.
    Shows institutional conviction and positioning.
    """
    try:
        # Get hedge fund holdings
        holdings = supabase.table("hedge_fund_holdings")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .order("market_value", desc=True)\
            .limit(20)\
            .execute()
        
        if not holdings.data:
            return {
                "status": "success",
                "symbol": symbol,
                "message": "No hedge fund holdings found",
                "holders": []
            }
        
        # Analyze positioning
        analysis = ai_analysis.analyze_hedge_fund_positions(symbol, holdings.data)
        
        return {
            "status": "success",
            "symbol": symbol,
            "top_holders": holdings.data[:10],
            "total_holders": len(holdings.data),
            "institutional_analysis": analysis
        }
    except Exception as e:
        logger.error(f"Error fetching hedge fund data: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/stocks/{symbol}/investment-thesis")
async def generate_investment_thesis(symbol: str, token: str = None):
    """
    Generate complete investment thesis combining:
    - Fundamentals (P/E, growth, quality)
    - Institutional positioning (13F)
    - Technicals
    - Sentiment
    """
    try:
        # Fetch all data
        fundamentals = supabase.table("fundamentals")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .single()\
            .execute()
        
        hedge_funds = supabase.table("hedge_fund_holdings")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .limit(10)\
            .execute()
        
        # Mock technicals (in production, fetch from Polygon)
        technicals = {
            "support": fundamentals.data.get("price", 0) * 0.95,
            "resistance": fundamentals.data.get("price", 0) * 1.05,
            "ma_50": fundamentals.data.get("price", 0) * 0.98,
            "ma_200": fundamentals.data.get("price", 0) * 0.90,
            "trend": "Uptrend"
        }
        
        # Mock sentiment (in production, fetch from NewsAPI)
        sentiment_score = 0.65  # Bullish
        
        # Generate thesis
        thesis = ai_analysis.generate_investment_thesis(
            symbol,
            fundamentals.data,
            hedge_funds.data or [],
            technicals,
            sentiment_score
        )
        
        return {
            "status": "success",
            "symbol": symbol,
            "investment_thesis": thesis
        }
    except Exception as e:
        logger.error(f"Error generating thesis: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

# ============ LONG-TERM INVESTMENT TRACKING ============

@router.post("/ideas/create")
async def create_investment_idea(idea: InvestmentIdea, token: str = None):
    """
    Create a long-term investment idea to track.
    """
    try:
        # In production, verify user from token
        user_id = "user-123"  # Mock
        
        upside_pct = ((idea.target_price_1yr - idea.entry_price) / idea.entry_price * 100)
        
        idea_data = {
            "user_id": user_id,
            "symbol": idea.symbol.upper(),
            "asset_type": idea.asset_type,
            "thesis": idea.thesis,
            "conviction_level": idea.conviction_level,
            "investment_horizon": idea.investment_horizon,
            "entry_price": idea.entry_price,
            "target_price_1yr": idea.target_price_1yr,
            "target_price_3yr": idea.target_price_3yr,
            "stop_loss": idea.stop_loss,
            "initial_allocation": idea.initial_allocation,
            "status": "active"
        }
        
        result = supabase.table("investment_ideas").insert(idea_data).execute()
        
        return {
            "status": "success",
            "idea_id": result.data[0]["id"],
            "symbol": idea.symbol,
            "upside": f"+{upside_pct:.1f}%",
            "message": "Investment idea created and tracking"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/ideas")
async def get_investment_ideas(token: str = None):
    """
    Get all long-term investment ideas for user.
    """
    try:
        user_id = "user-123"  # Mock
        
        ideas = supabase.table("investment_ideas")\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("status", "active")\
            .execute()
        
        # Calculate current returns
        for idea in ideas.data:
            # In production, fetch current price from market data
            current_price = idea["entry_price"] * 1.15  # Mock
            idea["current_return_pct"] = ((current_price - idea["entry_price"]) / idea["entry_price"] * 100)
            idea["current_price"] = current_price
        
        return {
            "status": "success",
            "ideas": ideas.data,
            "count": len(ideas.data)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============ COMMODITIES ============

@router.get("/commodities/{symbol}")
async def get_commodity_analysis(symbol: str, token: str = None):
    """
    Get comprehensive commodity analysis.
    Symbols: 'GC' (Gold), 'CL' (Oil), 'NG' (Natural Gas)
    """
    try:
        commodity_data = supabase.table("commodity_prices")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .single()\
            .execute()
        
        if not commodity_data.data:
            return {"status": "error", "message": f"No data for {symbol}"}
        
        commodity = commodity_data.data
        
        # Generate analysis
        analysis = ai_analysis.analyze_commodity(symbol, commodity)
        
        return {
            "status": "success",
            "symbol": symbol,
            "commodity_data": commodity,
            "analysis": analysis
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/commodities/alerts/create")
async def create_commodity_alert(alert: CommodityAlert, token: str = None):
    """
    Create commodity price alert.
    """
    try:
        user_id = "user-123"  # Mock
        
        alert_data = {
            "user_id": user_id,
            "commodity_symbol": alert.commodity_symbol.upper(),
            "alert_type": alert.alert_type,
            "trigger_condition": alert.trigger_condition,
            "is_active": True
        }
        
        result = supabase.table("commodity_alerts").insert(alert_data).execute()
        
        return {
            "status": "success",
            "alert_id": result.data[0]["id"],
            "message": f"Alert created for {alert.commodity_symbol}"
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/earnings-calendar")
async def get_earnings_calendar(days_ahead: int = 30, token: str = None):
    """
    Get upcoming earnings calendar for tracked stocks.
    """
    try:
        upcoming_date = (datetime.utcnow() + timedelta(days=days_ahead)).date()
        
        earnings = supabase.table("earnings_calendar")\
            .select("*")\
            .gte("earnings_date", datetime.utcnow().date().isoformat())\
            .lte("earnings_date", upcoming_date.isoformat())\
            .order("earnings_date", asc=True)\
            .execute()
        
        return {
            "status": "success",
            "earnings_events": earnings.data,
            "count": len(earnings.data)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/earnings/{symbol}/analysis")
async def get_earnings_analysis(symbol: str, token: str = None):
    """
    Analyze earnings as investment catalyst.
    """
    try:
        earnings = supabase.table("earnings_calendar")\
            .select("*")\
            .eq("symbol", symbol.upper())\
            .order("earnings_date", desc=True)\
            .limit(1)\
            .single()\
            .execute()
        
        if not earnings.data:
            return {"status": "error", "message": "No earnings data found"}
        
        analysis = ai_analysis.analyze_earnings_catalyst(symbol, earnings.data)
        
        return {
            "status": "success",
            "symbol": symbol,
            "earnings_data": earnings.data,
            "analysis": analysis
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
