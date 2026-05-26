from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, File, UploadFile
from fastapi.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
from datetime import datetime, timedelta
from typing import Optional, List
import anthropic
import json
import logging
from supabase import create_client, Client
from pydantic import BaseModel
import asyncio
import httpx

# Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_ANON_KEY")
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
POLYGON_API_KEY = os.getenv("POLYGON_API_KEY")
NEWS_API_KEY = os.getenv("NEWS_API_KEY")

# Initialize
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
claude_client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)
app = FastAPI(title="TradeEdge AI Backend")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ============ PYDANTIC MODELS ============

class TradeInput(BaseModel):
    pair: str
    timeframe: str
    entry_time: str
    entry_price: float
    position_type: str
    position_size: float
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None
    setup_type: Optional[str] = None
    setup_description: Optional[str] = None
    entry_reason: str

class TradeExit(BaseModel):
    trade_id: str
    exit_time: str
    exit_price: float
    exit_reason: str

class StrategyRule(BaseModel):
    rule_name: str
    pair: str
    timeframe: str
    condition_json: dict
    alert_channel: str = "telegram"

class SentimentUpdate(BaseModel):
    pair: str
    sentiment_score: float
    headline: str
    source: str

# ============ MIDDLEWARE ============

async def get_current_user(token: str) -> dict:
    """Verify JWT and return user"""
    try:
        user = supabase.auth.get_user(token)
        return user
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")

# ============ TRADE JOURNAL ENDPOINTS ============

@app.post("/api/trades/create")
async def create_trade(trade: TradeInput, token: str = None, background_tasks: BackgroundTasks = BackgroundTasks()):
    """
    Create a new trade entry.
    Automatically generates AI analysis in background.
    """
    try:
        user = await get_current_user(token)
        user_id = user.user.id
        
        # Calculate risk/reward
        if trade.stop_loss and trade.take_profit:
            risk = abs(trade.entry_price - trade.stop_loss)
            reward = abs(trade.take_profit - trade.entry_price)
            rr_ratio = reward / risk if risk > 0 else 0
        else:
            rr_ratio = None
        
        # Insert trade
        trade_record = {
            "user_id": user_id,
            "pair": trade.pair,
            "timeframe": trade.timeframe,
            "entry_time": trade.entry_time,
            "entry_price": trade.entry_price,
            "position_type": trade.position_type,
            "position_size": trade.position_size,
            "stop_loss": trade.stop_loss,
            "take_profit": trade.take_profit,
            "risk_reward_ratio": rr_ratio,
            "setup_type": trade.setup_type,
            "setup_description": trade.setup_description,
            "entry_reason": trade.entry_reason,
        }
        
        result = supabase.table("trades").insert(trade_record).execute()
        trade_id = result.data[0]["id"]
        
        # Background: Generate AI analysis
        background_tasks.add_task(generate_trade_analysis, trade_id, user_id, trade)
        
        return {
            "status": "success",
            "trade_id": trade_id,
            "message": "Trade created. AI analysis generating..."
        }
    except Exception as e:
        logger.error(f"Error creating trade: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/trades/{trade_id}/exit")
async def exit_trade(trade_id: str, exit_data: TradeExit, token: str = None, background_tasks: BackgroundTasks = BackgroundTasks()):
    """
    Close a trade and trigger comprehensive post-trade analysis.
    """
    try:
        user = await get_current_user(token)
        
        # Get trade
        trade = supabase.table("trades").select("*").eq("id", trade_id).single().execute()
        trade_data = trade.data
        
        # Calculate P&L
        if trade_data["position_type"] == "LONG":
            pnl = (exit_data.exit_price - trade_data["entry_price"]) * trade_data["position_size"]
        else:
            pnl = (trade_data["entry_price"] - exit_data.exit_price) * trade_data["position_size"]
        
        # Update trade
        update_data = {
            "exit_time": exit_data.exit_time,
            "exit_price": exit_data.exit_price,
            "exit_reason": exit_data.exit_reason,
            "profit_loss": pnl,
            "status": "closed",
            "updated_at": datetime.utcnow().isoformat()
        }
        
        supabase.table("trades").update(update_data).eq("id", trade_id).execute()
        
        # Background: Detailed AI post-trade analysis
        background_tasks.add_task(analyze_closed_trade, trade_id, user.user.id)
        
        return {
            "status": "success",
            "trade_id": trade_id,
            "profit_loss": pnl,
            "message": "Trade closed. Detailed analysis generating..."
        }
    except Exception as e:
        logger.error(f"Error exiting trade: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/trades")
async def get_trades(token: str = None, limit: int = 50, offset: int = 0):
    """Get user's trade journal"""
    try:
        user = await get_current_user(token)
        
        trades = supabase.table("trades")\
            .select("*")\
            .eq("user_id", user.user.id)\
            .order("created_at", desc=True)\
            .range(offset, offset + limit)\
            .execute()
        
        return {
            "status": "success",
            "trades": trades.data,
            "count": len(trades.data)
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/trades/analytics")
async def get_trade_analytics(token: str = None, days: int = 30):
    """
    Get comprehensive trade analytics for the user.
    """
    try:
        user = await get_current_user(token)
        user_id = user.user.id
        
        date_threshold = (datetime.utcnow() - timedelta(days=days)).isoformat()
        
        trades = supabase.table("trades")\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("status", "closed")\
            .gt("created_at", date_threshold)\
            .execute()
        
        trades_list = trades.data
        
        if not trades_list:
            return {
                "status": "success",
                "message": "No closed trades in this period",
                "analytics": {}
            }
        
        total_trades = len(trades_list)
        winning_trades = len([t for t in trades_list if t.get("profit_loss", 0) > 0])
        losing_trades = total_trades - winning_trades
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        total_pnl = sum(t.get("profit_loss", 0) for t in trades_list)
        avg_pnl = total_pnl / total_trades
        
        best_trade = max([t.get("profit_loss", 0) for t in trades_list])
        worst_trade = min([t.get("profit_loss", 0) for t in trades_list])
        
        setup_performance = {}
        for trade in trades_list:
            setup = trade.get("setup_type", "Unknown")
            if setup not in setup_performance:
                setup_performance[setup] = {"wins": 0, "losses": 0, "total_pnl": 0}
            
            if trade.get("profit_loss", 0) > 0:
                setup_performance[setup]["wins"] += 1
            else:
                setup_performance[setup]["losses"] += 1
            
            setup_performance[setup]["total_pnl"] += trade.get("profit_loss", 0)
        
        return {
            "status": "success",
            "period_days": days,
            "analytics": {
                "total_trades": total_trades,
                "winning_trades": winning_trades,
                "losing_trades": losing_trades,
                "win_rate": round(win_rate, 2),
                "total_pnl": round(total_pnl, 2),
                "avg_pnl": round(avg_pnl, 2),
                "best_trade": round(best_trade, 2),
                "worst_trade": round(worst_trade, 2),
                "setup_performance": setup_performance
            }
        }
    except Exception as e:
        logger.error(f"Error calculating analytics: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))

# ============ AI ANALYSIS FUNCTIONS ============

async def generate_trade_analysis(trade_id: str, user_id: str, trade: TradeInput):
    """Generate entry analysis using Claude"""
    try:
        prompt = f"""
You are an expert forex and crypto trader analyzing a trade entry setup.

Trade Details:
- Pair: {trade.pair}
- Timeframe: {trade.timeframe}
- Entry Price: {trade.entry_price}
- Position Type: {trade.position_type}
- Position Size: {trade.position_size}
- Stop Loss: {trade.stop_loss}
- Take Profit: {trade.take_profit}
- Setup Type: {trade.setup_type}
- Setup Description: {trade.setup_description}
- Entry Reason: {trade.entry_reason}

Provide a structured analysis covering:
1. Setup validity (is this a high-conviction setup?)
2. Risk/Reward assessment (is the risk/reward favorable?)
3. Key support/resistance levels to monitor
4. Potential exit triggers
5. Confidence level (0-100)
6. Key mistakes to avoid (if any)

Format as JSON with keys: validity, rr_assessment, key_levels, exit_triggers, confidence, warnings
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1000,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        analysis_text = response.content[0].text
        
        try:
            analysis = json.loads(analysis_text)
        except:
            analysis = {"analysis": analysis_text}
        
        supabase.table("trades").update({
            "ai_analysis": json.dumps(analysis),
            "ai_confidence_score": analysis.get("confidence", 50) / 100.0 if isinstance(analysis, dict) else 0.5
        }).eq("id", trade_id).execute()
        
        logger.info(f"Trade analysis generated for {trade_id}")
    except Exception as e:
        logger.error(f"Error generating trade analysis: {str(e)}")

async def analyze_closed_trade(trade_id: str, user_id: str):
    """Generate comprehensive post-trade analysis"""
    try:
        trade = supabase.table("trades").select("*").eq("id", trade_id).single().execute()
        trade_data = trade.data
        
        profit_loss = trade_data.get("profit_loss", 0)
        win_loss = "WIN" if profit_loss > 0 else "LOSS"
        
        prompt = f"""
You are an elite trade coach reviewing a completed trade.

TRADE SUMMARY:
- Pair: {trade_data['pair']}
- Timeframe: {trade_data['timeframe']}
- Position: {trade_data['position_type']} | Entry: {trade_data['entry_price']} | Exit: {trade_data['exit_price']}
- Result: {win_loss} (P&L: {profit_loss})
- Setup: {trade_data.get('setup_type', 'N/A')}
- Risk/Reward: {trade_data.get('risk_reward_ratio', 'N/A')}
- Entry Reason: {trade_data.get('entry_reason', '')}
- Exit Reason: {trade_data.get('exit_reason', '')}

Provide structured post-trade feedback:
1. What went RIGHT in this trade (be specific)
2. What went WRONG (if a loss, what was the setup failure?)
3. Pattern recognition (does this match your documented patterns?)
4. Mistakes made (execution, psychology, setup misidentification)
5. Next trade adjustments
6. Key lesson for next similar setup

Format as JSON with keys: strengths, weaknesses, pattern_match, mistakes, adjustments, lesson
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1500,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        analysis_text = response.content[0].text
        
        try:
            analysis = json.loads(analysis_text)
        except:
            analysis = {"analysis": analysis_text}
        
        supabase.table("trades").update({
            "ai_analysis": json.dumps(analysis),
            "updated_at": datetime.utcnow().isoformat()
        }).eq("id", trade_id).execute()
        
        logger.info(f"Closed trade analysis completed for {trade_id}")
    except Exception as e:
        logger.error(f"Error analyzing closed trade: {str(e)}")

# ============ MARKET STRUCTURE SCANNER ============

@app.post("/api/scanner/create-rule")
async def create_scanner_rule(rule: StrategyRule, token: str = None):
    """Create a market structure rule to monitor"""
    try:
        user = await get_current_user(token)
        
        rule_data = {
            "user_id": user.user.id,
            "rule_name": rule.rule_name,
            "pair": rule.pair,
            "timeframe": rule.timeframe,
            "condition_json": rule.condition_json,
            "alert_channel": rule.alert_channel,
            "is_active": True
        }
        
        result = supabase.table("strategy_rules").insert(rule_data).execute()
        
        return {
            "status": "success",
            "rule_id": result.data[0]["id"],
            "message": f"Rule '{rule.rule_name}' created. AI will monitor 24/7."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/api/scanner/rules")
async def get_scanner_rules(token: str = None):
    """Get all active monitoring rules"""
    try:
        user = await get_current_user(token)
        
        rules = supabase.table("strategy_rules")\
            .select("*")\
            .eq("user_id", user.user.id)\
            .eq("is_active", True)\
            .execute()
        
        return {
            "status": "success",
            "rules": rules.data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============ SENTIMENT INTELLIGENCE ============

@app.get("/api/sentiment/{pair}")
async def get_pair_sentiment(pair: str, token: str = None):
    """Get real-time sentiment for a pair"""
    try:
        user = await get_current_user(token)
        
        sentiment = supabase.table("sentiment_scores")\
            .select("*")\
            .eq("pair", pair)\
            .order("created_at", desc=True)\
            .limit(20)\
            .execute()
        
        if not sentiment.data:
            return {
                "status": "success",
                "message": "No sentiment data available yet",
                "data": []
            }
        
        scores = [s.get("sentiment_score", 0) for s in sentiment.data]
        avg_sentiment = sum(scores) / len(scores)
        
        if avg_sentiment > 0.2:
            direction = "BULLISH"
        elif avg_sentiment < -0.2:
            direction = "BEARISH"
        else:
            direction = "NEUTRAL"
        
        return {
            "status": "success",
            "pair": pair,
            "aggregate_sentiment": round(avg_sentiment, 2),
            "direction": direction,
            "recent_headlines": sentiment.data[:5]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============ NOTIFICATIONS ============

@app.get("/api/notifications")
async def get_notifications(token: str = None, limit: int = 20):
    """Get user's notifications"""
    try:
        user = await get_current_user(token)
        
        notifications = supabase.table("notifications")\
            .select("*")\
            .eq("user_id", user.user.id)\
            .order("sent_at", desc=True)\
            .limit(limit)\
            .execute()
        
        return {
            "status": "success",
            "notifications": notifications.data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============ HEALTH CHECK ============

@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "timestamp": datetime.utcnow().isoformat()
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
