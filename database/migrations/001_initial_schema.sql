-- TradeEdge AI Core Schema
-- Supabase PostgreSQL migration

-- Users table (Supabase auth integration)
CREATE TABLE IF NOT EXISTS users (
  id UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  username TEXT UNIQUE NOT NULL,
  email TEXT UNIQUE NOT NULL,
  subscription_tier TEXT DEFAULT 'free' CHECK (subscription_tier IN ('free', 'starter', 'pro', 'elite')),
  razorpay_customer_id TEXT,
  trading_experience_level TEXT DEFAULT 'intermediate',
  preferred_instruments TEXT[] DEFAULT '{}',
  timezone TEXT DEFAULT 'Asia/Kolkata',
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Trade Journal entries
CREATE TABLE IF NOT EXISTS trades (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  pair TEXT NOT NULL,
  timeframe TEXT NOT NULL,
  entry_time TIMESTAMP NOT NULL,
  exit_time TIMESTAMP,
  entry_price DECIMAL(20,8) NOT NULL,
  exit_price DECIMAL(20,8),
  position_type TEXT NOT NULL CHECK (position_type IN ('LONG', 'SHORT')),
  position_size DECIMAL(20,8) NOT NULL,
  stop_loss DECIMAL(20,8),
  take_profit DECIMAL(20,8),
  risk_amount DECIMAL(20,8),
  profit_loss DECIMAL(20,8),
  risk_reward_ratio DECIMAL(10,2),
  setup_type TEXT,
  setup_description TEXT,
  entry_reason TEXT,
  exit_reason TEXT,
  mistakes_identified TEXT[],
  tags TEXT[] DEFAULT '{}',
  ai_analysis TEXT,
  ai_confidence_score DECIMAL(3,2),
  screenshot_urls TEXT[] DEFAULT '{}',
  status TEXT DEFAULT 'closed' CHECK (status IN ('open', 'closed', 'pending')),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  CONSTRAINT valid_prices CHECK (entry_price > 0 AND (exit_price IS NULL OR exit_price > 0))
);

-- Market Structure Alerts
CREATE TABLE IF NOT EXISTS market_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  pair TEXT NOT NULL,
  timeframe TEXT NOT NULL,
  alert_type TEXT NOT NULL CHECK (alert_type IN ('BOS', 'CHoCH', 'FVG', 'Liquidity', 'Order Block', 'Custom')),
  price_level DECIMAL(20,8),
  alert_description TEXT,
  triggered_at TIMESTAMP,
  is_active BOOLEAN DEFAULT TRUE,
  notified BOOLEAN DEFAULT FALSE,
  created_at TIMESTAMP DEFAULT NOW()
);

-- Strategy Rules (user-defined alert conditions)
CREATE TABLE IF NOT EXISTS strategy_rules (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  rule_name TEXT NOT NULL,
  pair TEXT NOT NULL,
  timeframe TEXT NOT NULL,
  condition_json JSONB NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  alert_channel TEXT DEFAULT 'telegram' CHECK (alert_channel IN ('telegram', 'whatsapp', 'both')),
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Sentiment data
CREATE TABLE IF NOT EXISTS sentiment_scores (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  source TEXT NOT NULL CHECK (source IN ('news', 'twitter', 'reddit', 'blend')),
  pair TEXT NOT NULL,
  sentiment_score DECIMAL(3,2),
  headline TEXT,
  url TEXT,
  impact_level TEXT CHECK (impact_level IN ('low', 'medium', 'high')),
  processed_at TIMESTAMP DEFAULT NOW(),
  created_at TIMESTAMP DEFAULT NOW()
);

-- Macro correlation data
CREATE TABLE IF NOT EXISTS macro_correlations (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  pair_1 TEXT NOT NULL,
  pair_2 TEXT NOT NULL,
  correlation_coefficient DECIMAL(3,2),
  timeframe TEXT,
  calculated_at TIMESTAMP DEFAULT NOW(),
  is_active BOOLEAN DEFAULT TRUE
);

-- Alerts/notifications sent
CREATE TABLE IF NOT EXISTS notifications (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  notification_type TEXT NOT NULL,
  message TEXT NOT NULL,
  alert_id UUID,
  channel TEXT DEFAULT 'telegram',
  sent_at TIMESTAMP DEFAULT NOW(),
  read_at TIMESTAMP
);

-- Trade performance analytics
CREATE TABLE IF NOT EXISTS trade_analytics (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  metric_date DATE NOT NULL,
  total_trades INT DEFAULT 0,
  winning_trades INT DEFAULT 0,
  losing_trades INT DEFAULT 0,
  win_rate DECIMAL(5,2),
  total_profit_loss DECIMAL(20,8),
  avg_profit_loss DECIMAL(20,8),
  best_trade DECIMAL(20,8),
  worst_trade DECIMAL(20,8),
  avg_risk_reward DECIMAL(10,2),
  setup_performance JSONB,
  created_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id, metric_date)
);

-- Subscription & payments
CREATE TABLE IF NOT EXISTS subscriptions (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  tier TEXT NOT NULL CHECK (tier IN ('starter', 'pro', 'elite')),
  razorpay_subscription_id TEXT,
  monthly_price_paise INT,
  status TEXT DEFAULT 'active' CHECK (status IN ('active', 'paused', 'canceled')),
  started_at TIMESTAMP DEFAULT NOW(),
  next_billing_date TIMESTAMP,
  canceled_at TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_trades_user_pair ON trades(user_id, pair);
CREATE INDEX idx_trades_created ON trades(user_id, created_at DESC);
CREATE INDEX idx_market_alerts_user ON market_alerts(user_id, is_active);
CREATE INDEX idx_strategy_rules_user ON strategy_rules(user_id, is_active);
CREATE INDEX idx_sentiment_pair ON sentiment_scores(pair, created_at DESC);
CREATE INDEX idx_notifications_user ON notifications(user_id, read_at);
CREATE INDEX idx_analytics_user_date ON trade_analytics(user_id, metric_date DESC);

-- Enable Row Level Security (RLS)
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE trades ENABLE ROW LEVEL SECURITY;
ALTER TABLE market_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE strategy_rules ENABLE ROW LEVEL SECURITY;
ALTER TABLE notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE subscriptions ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can only read their own data" ON users
  FOR SELECT USING (auth.uid() = id);

CREATE POLICY "Users can only read their own trades" ON trades
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can insert trades" ON trades
  FOR INSERT WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update their own trades" ON trades
  FOR UPDATE USING (auth.uid() = user_id);

CREATE POLICY "Users can only read their own alerts" ON market_alerts
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can only read their own rules" ON strategy_rules
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can only read their own notifications" ON notifications
  FOR SELECT USING (auth.uid() = user_id);