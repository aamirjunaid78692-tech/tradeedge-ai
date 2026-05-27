import anthropic
import json
import logging
from typing import Dict, Any
import os

logger = logging.getLogger(__name__)
claude_client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))

# ============ FUNDAMENTAL ANALYSIS ============

def analyze_fundamentals(symbol: str, fundamentals: Dict[str, Any]) -> Dict[str, Any]:
    """
    Comprehensive fundamental analysis using Claude AI.
    Analyzes: Valuation, Growth, Quality, Dividend, Analyst consensus
    """
    try:
        prompt = f"""
You are an elite equity analyst. Provide comprehensive fundamental analysis for {symbol}.

Current Data:
- Price: ${fundamentals.get('price', 'N/A')}
- P/E Ratio: {fundamentals.get('pe_ratio', 'N/A')}
- PEG Ratio: {fundamentals.get('peg_ratio', 'N/A')}
- Price to Book: {fundamentals.get('price_to_book', 'N/A')}
- Revenue Growth (YoY): {fundamentals.get('revenue_growth_yoy', 'N/A')}%
- Earnings Growth (YoY): {fundamentals.get('earnings_growth_yoy', 'N/A')}%
- ROE: {fundamentals.get('roe', 'N/A')}%
- Debt to Equity: {fundamentals.get('debt_to_equity', 'N/A')}
- Free Cash Flow: ${fundamentals.get('fcf_per_share', 'N/A')}
- Dividend Yield: {fundamentals.get('dividend_yield', 'N/A')}%
- Analyst Rating: {fundamentals.get('analyst_rating', 'N/A')}
- Target Price: ${fundamentals.get('analyst_target_price', 'N/A')}
- Upside to Target: {fundamentals.get('analyst_target_upside', 'N/A')}%
- Insider Sentiment: {fundamentals.get('insider_sentiment', 'N/A')}

Provide structured analysis covering:
1. Valuation Assessment (Is it cheap, fair, or expensive?)
2. Growth Profile (Is growth sustainable?)
3. Quality & Profitability (How strong is the business?)
4. Financial Health (Debt levels, cash flow quality)
5. Dividend Sustainability (If applicable)
6. Investment Rating (Strong Buy, Buy, Hold, Sell, Strong Sell)
7. 1-Year Target Price and Upside/Downside %
8. Key Risks (Bear case)
9. Key Catalysts (Bull case)
10. Ideal Investor Profile (Growth investor? Value investor? Income? Speculator?)

Format as JSON with keys: valuation_assessment, growth_profile, quality_score, financial_health, dividend_analysis, rating, target_price_1yr, upside_pct, risks, catalysts, investor_profile, conviction_score
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        
        analysis_text = response.content[0].text
        
        try:
            analysis = json.loads(analysis_text)
        except:
            analysis = {"analysis": analysis_text}
        
        return {
            "status": "success",
            "symbol": symbol,
            "analysis": analysis,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in fundamental analysis: {str(e)}")
        return {"status": "error", "message": str(e)}

# ============ HEDGE FUND ANALYSIS ============

def analyze_hedge_fund_positions(symbol: str, hedge_fund_data: list) -> Dict[str, Any]:
    """
    Analyze 13F hedge fund positions for institutional conviction.
    """
    try:
        top_funds = hedge_fund_data[:10]  # Top 10 holders
        
        fund_summary = "\n".join([
            f"- {f['fund_name']}: {f['shares_held']} shares (${f['market_value']/1e9:.1f}B), "
            f"Position change: {f['shares_change_pct']:+.1f}%"
            for f in top_funds
        ])
        
        prompt = f"""
You are an institutional investor analyst. Analyze 13F hedge fund positions for {symbol}.

Top 10 Hedge Fund Holders:
{fund_summary}

Analyze:
1. Conviction Level - How many top funds are increasing/holding positions?
2. Institutional Trend - Are institutions accumulating or distributing?
3. Quality of Holders - Who are the major holders? (Berkshire, Renaissance, Citadel, etc.)
4. Sector Rotation - Does this indicate sector trend?
5. Forward Indicator - What does this tell us about stock outlook?
6. Confidence in Position - Based on institutional positioning

Format as JSON: conviction_level (1-10), trend (accumulating/distributing/flat), quality_of_holders, sector_implications, forward_outlook, confidence_score
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        analysis_text = response.content[0].text
        
        try:
            analysis = json.loads(analysis_text)
        except:
            analysis = {"analysis": analysis_text}
        
        return {
            "status": "success",
            "symbol": symbol,
            "hedge_fund_analysis": analysis,
            "top_holders": top_funds,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error in hedge fund analysis: {str(e)}")
        return {"status": "error", "message": str(e)}

# ============ COMBINED INVESTMENT ANALYSIS ============

def generate_investment_thesis(symbol: str, fundamentals: Dict, hedge_funds: list, technicals: Dict, sentiment: float) -> Dict[str, Any]:
    """
    Generate comprehensive investment thesis combining:
    - Fundamentals (P/E, growth, quality)
    - Institutional positioning (13F)
    - Technicals (chart patterns, support/resistance)
    - Sentiment (news, Reddit, analyst)
    """
    try:
        prompt = f"""
You are a top-tier investment strategist. Create a comprehensive investment thesis for {symbol}.

DATA INPUTS:

1. FUNDAMENTALS:
   - P/E: {fundamentals.get('pe_ratio', 'N/A')} | PEG: {fundamentals.get('peg_ratio', 'N/A')}
   - Revenue Growth: {fundamentals.get('revenue_growth_yoy', 'N/A')}% | EPS Growth: {fundamentals.get('earnings_growth_yoy', 'N/A')}%
   - ROE: {fundamentals.get('roe', 'N/A')}% | Debt/Equity: {fundamentals.get('debt_to_equity', 'N/A')}
   - Analyst Target: ${fundamentals.get('analyst_target_price', 'N/A')} (+{fundamentals.get('analyst_target_upside', 'N/A')}%)

2. INSTITUTIONAL POSITIONING:
   - Top {len(hedge_funds)} hedge fund holders
   - Trend: {'Accumulating' if sum(f.get('shares_change', 0) for f in hedge_funds) > 0 else 'Distributing'}

3. TECHNICAL ANALYSIS:
   - Support: ${technicals.get('support', 'N/A')} | Resistance: ${technicals.get('resistance', 'N/A')}
   - 50-day MA: ${technicals.get('ma_50', 'N/A')} | 200-day MA: ${technicals.get('ma_200', 'N/A')}
   - Trend: {technicals.get('trend', 'N/A')}

4. SENTIMENT:
   - Score: {sentiment:.2f} (-1=bearish, +1=bullish)
   - Analyst Consensus: {fundamentals.get('analyst_rating', 'N/A')}

Generate:
1. Investment Thesis (Bull Case) - 2-3 paragraphs
2. Bear Case - Key risks
3. Ideal Time Horizon - 6mo, 1yr, 3yr, 5yr+
4. Entry Price Range
5. Target Price (1-year, 3-year)
6. Stop Loss Level
7. Position Size Recommendation
8. Conviction Level (1-10)
9. Required Catalyst
10. Investor Profile (Growth/Value/Income/Speculative)

Format as JSON.
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        thesis_text = response.content[0].text
        
        try:
            thesis = json.loads(thesis_text)
        except:
            thesis = {"thesis": thesis_text}
        
        return {
            "status": "success",
            "symbol": symbol,
            "investment_thesis": thesis,
            "timestamp": __import__('datetime').datetime.utcnow().isoformat()
        }
    except Exception as e:
        logger.error(f"Error generating investment thesis: {str(e)}")
        return {"status": "error", "message": str(e)}

# ============ EARNINGS IMPACT ANALYSIS ============

def analyze_earnings_catalyst(symbol: str, earnings_data: Dict) -> Dict[str, Any]:
    """
    Analyze earnings as investment catalyst.
    """
    try:
        prompt = f"""
You are earnings strategist. Analyze {symbol} earnings catalyst.

Earnings Data:
- Date: {earnings_data.get('earnings_date', 'N/A')}
- EPS Estimate: ${earnings_data.get('eps_estimate', 'N/A')}
- EPS Actual: ${earnings_data.get('eps_actual', 'N/A')} (Surprise: {earnings_data.get('earnings_surprise_pct', 'N/A')}%)
- Revenue Estimate: ${earnings_data.get('revenue_estimate', 'N/A')}B
- Revenue Actual: ${earnings_data.get('revenue_actual', 'N/A')}B
- Guidance: {earnings_data.get('guidance_outlook', 'N/A')}

Analyze:
1. Beat vs. Miss - Quality of surprise
2. Forward Guidance - What management said
3. Catalyst Impact - How important was earnings?
4. Stock Reaction - Up/down and % move
5. Re-rating Risk - P/E expansion/compression likely?
6. Next Catalyst - When's the next event?

Format as JSON.
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        analysis_text = response.content[0].text
        
        try:
            analysis = json.loads(analysis_text)
        except:
            analysis = {"analysis": analysis_text}
        
        return {
            "status": "success",
            "symbol": symbol,
            "earnings_analysis": analysis
        }
    except Exception as e:
        logger.error(f"Error in earnings analysis: {str(e)}")
        return {"status": "error", "message": str(e)}

# ============ COMMODITY ANALYSIS ============

def analyze_commodity(symbol: str, commodity_data: Dict) -> Dict[str, Any]:
    """
    Analyze commodities with macro context.
    """
    try:
        commodity_map = {
            "GC": "Gold",
            "CL": "Crude Oil",
            "NG": "Natural Gas"
        }
        
        commodity_name = commodity_map.get(symbol, symbol)
        
        prompt = f"""
You are a commodities strategist. Analyze {commodity_name} ({symbol}).

Market Data:
- Price: ${commodity_data.get('price', 'N/A')}
- Support: ${commodity_data.get('support_level', 'N/A')} | Resistance: ${commodity_data.get('resistance_level', 'N/A')}
- 50-day MA: ${commodity_data.get('moving_avg_50', 'N/A')} | 200-day MA: ${commodity_data.get('moving_avg_200', 'N/A')}
- Supply Situation: {commodity_data.get('supply_situation', 'N/A')}
- Demand Outlook: {commodity_data.get('demand_outlook', 'N/A')}
- Geopolitical Risk: {commodity_data.get('geopolitical_risk', 'N/A')}
- Inflation Hedge Status: {commodity_data.get('inflation_hedge_status', 'N/A')}

Analyze:
1. Current Trend - Uptrend, downtrend, consolidation?
2. Supply/Demand Dynamics
3. Macro Drivers (USD, rates, inflation, energy)
4. Geopolitical Catalysts
5. Best Use Case (Hedge inflation? Diversification? Speculation?)
6. Buy/Sell Levels for next 3-6 months
7. Risk/Reward Assessment

Format as JSON: trend, supply_demand_outlook, macro_drivers, catalysts, use_case, buy_level, sell_level, risk_reward, conviction
"""
        
        response = claude_client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}]
        )
        
        analysis_text = response.content[0].text
        
        try:
            analysis = json.loads(analysis_text)
        except:
            analysis = {"analysis": analysis_text}
        
        return {
            "status": "success",
            "symbol": symbol,
            "commodity_name": commodity_name,
            "analysis": analysis
        }
    except Exception as e:
        logger.error(f"Error in commodity analysis: {str(e)}")
        return {"status": "error", "message": str(e)}
