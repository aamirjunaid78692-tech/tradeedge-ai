-- TradeEdge AI Extended Schema - Fundamentals, 13F Data, Long-term Investing

-- Fundamental Data (Updated Daily)
CREATE TABLE IF NOT EXISTS fundamentals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  symbol TEXT NOT NULL UNIQUE,
  asset_type TEXT CHECK (asset_type IN ('stock', 'crypto', 'etf')),
  company_name TEXT,
  sector TEXT,
  industry TEXT,
  
  -- Valuation metrics
  price DECIMAL(20,8),
  market_cap BIGINT,
  pe_ratio DECIMAL(10,2),
  peg_ratio DECIMAL(10,2),
  price_to_book DECIMAL(10,2),
  price_to_sales DECIMAL(10,2),
  
  -- Growth metrics
  revenue_ttm BIGINT,
  earnings_per_share DECIMAL(10,4),
  revenue_growth_yoy DECIMAL(10,2),
  earnings_growth_yoy DECIMAL(10,2),
  fcf_per_share DECIMAL(10,2),
  
  -- Quality metrics
  debt_to_equity DECIMAL(10,2),
  current_ratio DECIMAL(10,2),
  roe DECIMAL(10,2),
  roa DECIMAL(10,2),
  
  -- Dividend info
  dividend_yield DECIMAL(10,2),
  dividend_payout_ratio DECIMAL(10,2),
  
  -- Analysis
  analyst_rating TEXT, -- 'Strong Buy', 'Buy', 'Hold', 'Sell', 'Strong Sell'
  analyst_target_price DECIMAL(20,8),
  analyst_target_upside DECIMAL(10,2),
  insider_sentiment TEXT, -- 'Very Bullish', 'Bullish', 'Neutral', 'Bearish'
  
  updated_at TIMESTAMP DEFAULT NOW(),
  CONSTRAINT valid_metrics CHECK (pe_ratio > 0 OR pe_ratio IS NULL)
);

-- 13F Hedge Fund Holdings (Updated Quarterly)
CREATE TABLE IF NOT EXISTS hedge_fund_holdings (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  fund_name TEXT NOT NULL,
  cik TEXT NOT NULL, -- SEC Central Index Key
  symbol TEXT NOT NULL,
  shares_held BIGINT,
  market_value BIGINT,
  position_size_pct DECIMAL(10,2), -- % of fund portfolio
  
  -- Change tracking
  shares_change BIGINT, -- vs previous quarter
  shares_change_pct DECIMAL(10,2),
  new_position BOOLEAN DEFAULT FALSE, -- First time holding
  exited_position BOOLEAN DEFAULT FALSE, -- Sold out completely
  
  -- Conviction levels
  position_conviction TEXT CHECK (position_conviction IN ('Increased', 'Maintained', 'Decreased', 'Exited')),
  
  filing_date DATE NOT NULL,
  quarter TEXT, -- 'Q1 2024', 'Q2 2024', etc
  created_at TIMESTAMP DEFAULT NOW()
);

-- Top Hedge Funds We Track (Institutional Investors)
CREATE TABLE IF NOT EXISTS tracked_hedge_funds (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  fund_name TEXT UNIQUE NOT NULL,
  cik TEXT UNIQUE NOT NULL,
  aum_billion DECIMAL(10,2), -- Assets under management
  strategy TEXT, -- 'Value', 'Growth', 'Tech', 'Multi-strategy', etc
  sector_focus TEXT,
  
  -- Reputation
  founder_name TEXT,
  track_record TEXT, -- '15% annual return', etc
  notable_bets TEXT[], -- Recent high-conviction positions
  
  tracked BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Earnings Calendar
CREATE TABLE IF NOT EXISTS earnings_calendar (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  symbol TEXT NOT NULL,
  company_name TEXT,
  earnings_date DATE NOT NULL,
  earnings_time TEXT, -- 'Before Market Open', 'After Market Close'
  eps_estimate DECIMAL(10,4),
  eps_actual DECIMAL(10,4),
  revenue_estimate BIGINT,
  revenue_actual BIGINT,
  earnings_surprise_pct DECIMAL(10,2),
  
  guidance_outlook TEXT, -- 'Positive', 'Neutral', 'Negative'
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(symbol, earnings_date)
);

-- Long-term Investment Ideas (User Portfolio Tracking)
CREATE TABLE IF NOT EXISTS investment_ideas (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  symbol TEXT NOT NULL,
  asset_type TEXT CHECK (asset_type IN ('stock', 'etf', 'crypto')),
  
  -- Investment thesis
  thesis TEXT NOT NULL, -- Why buying this long-term
  conviction_level INT CHECK (conviction_level >= 1 AND conviction_level <= 10),
  investment_horizon TEXT CHECK (investment_horizon IN ('6 months', '1 year', '3 years', '5+ years')),
  
  -- Position tracking
  entry_price DECIMAL(20,8),
  entry_date DATE,
  initial_allocation DECIMAL(10,2), -- % of portfolio
  current_price DECIMAL(20,8),
  current_allocation DECIMAL(10,2),
  
  -- Targets
  target_price_1yr DECIMAL(20,8),
  target_price_3yr DECIMAL(20,8),
  stop_loss DECIMAL(20,8),
  
  -- Tracking
  quarterly_reviews JSONB, -- [{date, comment, price_then, outlook}]
  why_holding TEXT,
  sell_criteria TEXT, -- When to exit
  
  status TEXT DEFAULT 'active' CHECK (status IN ('active', 'closed', 'monitoring')),
  closed_at TIMESTAMP,
  closed_price DECIMAL(20,8),
  realized_return DECIMAL(10,2),
  
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Commodity Price Tracking
CREATE TABLE IF NOT EXISTS commodity_prices (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  symbol TEXT NOT NULL, -- 'GC' (Gold), 'CL' (Oil), 'NG' (Natural Gas)
  commodity_name TEXT NOT NULL,
  
  price DECIMAL(20,8),
  price_change_pct DECIMAL(10,2),
  
  -- Technicals
  support_level DECIMAL(20,8),
  resistance_level DECIMAL(20,8),
  moving_avg_50 DECIMAL(20,8),
  moving_avg_200 DECIMAL(20,8),
  
  -- Fundamentals
  supply_situation TEXT, -- 'Tight', 'Balanced', 'Surplus'
  demand_outlook TEXT,
  geopolitical_risk TEXT, -- For oil: OPEC, Middle East tensions
  inflation_hedge_status TEXT, -- How it's trading vs inflation
  
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Commodities Alerts (User Interest)
CREATE TABLE IF NOT EXISTS commodity_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  commodity_symbol TEXT NOT NULL,
  
  alert_type TEXT CHECK (alert_type IN ('price_level', 'breakout', 'divergence', 'supply_shock')),
  trigger_condition JSONB, -- {price_above: 1950, or_breakout_above: 1960}
  
  is_active BOOLEAN DEFAULT TRUE,
  triggered_at TIMESTAMP,
  notified BOOLEAN DEFAULT FALSE,
  
  created_at TIMESTAMP DEFAULT NOW()
);

-- AI Investment Analysis Cache
CREATE TABLE IF NOT EXISTS investment_analysis_cache (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  symbol TEXT NOT NULL,
  analysis_type TEXT CHECK (analysis_type IN ('fundamental', 'technical', 'sentiment', 'hedge_fund')),
  
  -- Claude AI Analysis
  analysis_text TEXT,
  investment_rating TEXT, -- 'Strong Buy', 'Buy', 'Hold', 'Sell', 'Strong Sell'
  target_price DECIMAL(20,8),
  upside_pct DECIMAL(10,2),
  risks TEXT,
  catalysts TEXT,
  
  confidence_score DECIMAL(3,2),
  generated_at TIMESTAMP DEFAULT NOW(),
  expires_at TIMESTAMP, -- Refresh daily
  
  UNIQUE(symbol, analysis_type)
);

-- Earnings Impact Tracking
CREATE TABLE IF NOT EXISTS earnings_impacts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  symbol TEXT NOT NULL,
  earnings_date DATE NOT NULL,
  
  -- Pre-earnings
  price_before DECIMAL(20,8),
  iv_before DECIMAL(10,2), -- Implied volatility
  expected_move_pct DECIMAL(10,2),
  
  -- Post-earnings (24 hours)
  price_after DECIMAL(20,8),
  actual_move_pct DECIMAL(10,2),
  gap_direction TEXT, -- 'Up', 'Down'
  
  -- Correlation for traders
  vix_during_earnings DECIMAL(10,2),
  sector_movement TEXT,
  
  created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX idx_fundamentals_symbol ON fundamentals(symbol);
CREATE INDEX idx_fundamentals_sector ON fundamentals(sector);
CREATE INDEX idx_hedge_fund_symbol ON hedge_fund_holdings(symbol);
CREATE INDEX idx_hedge_fund_fund ON hedge_fund_holdings(fund_name);
CREATE INDEX idx_earnings_date ON earnings_calendar(earnings_date);
CREATE INDEX idx_earnings_symbol ON earnings_calendar(symbol);
CREATE INDEX idx_investment_ideas_user ON investment_ideas(user_id, status);
CREATE INDEX idx_investment_ideas_symbol ON investment_ideas(symbol);
CREATE INDEX idx_commodity_symbol ON commodity_prices(symbol);
CREATE INDEX idx_analysis_cache_symbol ON investment_analysis_cache(symbol, analysis_type);

-- Enable RLS
ALTER TABLE fundamentals ENABLE ROW LEVEL SECURITY;
ALTER TABLE hedge_fund_holdings ENABLE ROW LEVEL SECURITY;
ALTER TABLE investment_ideas ENABLE ROW LEVEL SECURITY;
ALTER TABLE commodity_alerts ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can only read their investment ideas" ON investment_ideas
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert investment ideas" ON investment_ideas
  FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their investment ideas" ON investment_ideas
  FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Everyone can read fundamentals" ON fundamentals
  FOR SELECT USING (TRUE);

CREATE POLICY "Everyone can read hedge fund data" ON hedge_fund_holdings
  FOR SELECT USING (TRUE);

CREATE POLICY "Everyone can read commodities" ON commodity_prices
  FOR SELECT USING (TRUE);
