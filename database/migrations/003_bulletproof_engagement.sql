-- BULLETPROOF ENGAGEMENT & RETENTION SYSTEM
-- All tables for onboarding, retention, community, support, and monetization

-- User engagement tracking
CREATE TABLE IF NOT EXISTS user_engagement (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  -- Engagement metrics
  first_active TIMESTAMP DEFAULT NOW(),
  last_active TIMESTAMP DEFAULT NOW(),
  days_since_signup INT DEFAULT 0,
  
  -- Activity tracking
  posts_count INT DEFAULT 0,
  comments_count INT DEFAULT 0,
  questions_asked INT DEFAULT 0,
  helps_given INT DEFAULT 0,
  trades_logged INT DEFAULT 0,
  
  -- Engagement score
  engagement_score DECIMAL(10,2) DEFAULT 0,
  churn_risk_score DECIMAL(3,2) DEFAULT 0, -- 0-1 scale
  
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id)
);

-- Onboarding progression
CREATE TABLE IF NOT EXISTS onboarding_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  -- Onboarding stages
  stage INT DEFAULT 0, -- 0=welcome, 1=preferences, 2=first_trade, 3=community, 4=complete
  stage_completed_at TIMESTAMP,
  
  -- Preferences
  preferred_market TEXT, -- 'forex', 'crypto', 'stocks', 'commodities'
  trading_experience TEXT, -- 'beginner', 'intermediate', 'advanced'
  notification_preference TEXT, -- 'push', 'email', 'discord', 'all'
  timezone TEXT DEFAULT 'Asia/Kolkata',
  
  -- First actions
  first_trade_logged BOOLEAN DEFAULT FALSE,
  first_trade_logged_at TIMESTAMP,
  first_question_asked BOOLEAN DEFAULT FALSE,
  first_community_help BOOLEAN DEFAULT FALSE,
  
  -- Habit formation
  visited_day_1 BOOLEAN DEFAULT FALSE,
  visited_day_7 BOOLEAN DEFAULT FALSE,
  visited_day_30 BOOLEAN DEFAULT FALSE,
  
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id)
);

-- User achievements and gamification
CREATE TABLE IF NOT EXISTS achievements (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  achievement_name TEXT NOT NULL,
  achievement_type TEXT CHECK (achievement_type IN ('milestone', 'streak', 'help', 'trading', 'special')),
  
  -- Achievement data
  points INT DEFAULT 0,
  badge_earned TEXT, -- badge name/icon
  description TEXT,
  
  earned_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id, achievement_name)
);

-- Leaderboard and rankings
CREATE TABLE IF NOT EXISTS leaderboard (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  -- Scores
  total_points INT DEFAULT 0,
  trading_wins INT DEFAULT 0,
  community_helps INT DEFAULT 0,
  streak_days INT DEFAULT 0, -- current streak
  
  -- Rankings
  global_rank INT,
  monthly_rank INT,
  weekly_rank INT,
  
  -- Performance
  monthly_win_rate DECIMAL(5,2),
  monthly_total_trades INT,
  
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id)
);

-- Daily challenges
CREATE TABLE IF NOT EXISTS daily_challenges (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  challenge_type TEXT NOT NULL, -- 'bos_master', 'earnings_expert', 'helper', 'journal_master'
  week_number INT,
  
  -- Challenge data
  required_actions INT, -- how many to complete
  completed_actions INT DEFAULT 0,
  completed BOOLEAN DEFAULT FALSE,
  
  -- Rewards
  points_reward INT,
  points_earned INT DEFAULT 0,
  special_reward TEXT, -- 'pro_tier_free', 'featured', etc
  
  created_at TIMESTAMP DEFAULT NOW(),
  completed_at TIMESTAMP,
  UNIQUE(user_id, week_number, challenge_type)
);

-- Support tickets and FAQ
CREATE TABLE IF NOT EXISTS support_tickets (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  question TEXT NOT NULL,
  category TEXT, -- 'setup', 'risk_management', 'platform', 'billing'
  
  -- Resolution
  status TEXT DEFAULT 'open' CHECK (status IN ('open', 'answered', 'resolved')),
  bot_answer TEXT, -- auto-generated FAQ response
  community_answer TEXT, -- community response
  founder_answer TEXT, -- founder response
  
  -- Tracking
  response_time INT, -- minutes to first response
  helpful_rating INT, -- 1-5 stars
  
  created_at TIMESTAMP DEFAULT NOW(),
  resolved_at TIMESTAMP,
  UNIQUE(user_id, question)
);

-- Community helpers tracking
CREATE TABLE IF NOT EXISTS community_helpers (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  expertise_areas TEXT[], -- ['forex', 'risk_management', 'psychology']
  answers_given INT DEFAULT 0,
  helpful_rating DECIMAL(3,2), -- avg rating from helped users
  
  helper_tier TEXT DEFAULT 'community', -- 'community', 'moderator', 'expert'
  verified BOOLEAN DEFAULT FALSE,
  
  reward_points INT DEFAULT 0,
  monthly_recognition INT DEFAULT 0,
  
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id)
);

-- Retention alerts and actions
CREATE TABLE IF NOT EXISTS retention_alerts (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  alert_type TEXT CHECK (alert_type IN ('inactive', 'losing_streak', 'no_trades', 'overwhelmed', 'about_to_churn')),
  
  -- Alert data
  severity TEXT CHECK (severity IN ('low', 'medium', 'high')),
  reason TEXT, -- why alert triggered
  
  -- Action
  action_taken TEXT, -- message sent, call scheduled, etc
  action_taken_at TIMESTAMP,
  
  -- Result
  user_responded BOOLEAN DEFAULT FALSE,
  response_at TIMESTAMP,
  retention_success BOOLEAN, -- did they stay?
  
  created_at TIMESTAMP DEFAULT NOW(),
  resolved_at TIMESTAMP
);

-- Referral system
CREATE TABLE IF NOT EXISTS referrals (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  referrer_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  referred_id UUID REFERENCES users(id) ON DELETE CASCADE,
  
  referral_link TEXT UNIQUE,
  referral_code TEXT UNIQUE,
  
  -- Tracking
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'converted', 'paid')),
  converted_at TIMESTAMP,
  paid_tier_reached_at TIMESTAMP,
  
  -- Rewards
  referrer_reward INT, -- months free
  referred_reward INT,
  reward_earned BOOLEAN DEFAULT FALSE,
  
  created_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(referrer_id, referred_id)
);

-- User feedback
CREATE TABLE IF NOT EXISTS user_feedback (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  feedback_type TEXT, -- 'bug_report', 'feature_request', 'improvement', 'satisfaction'
  title TEXT,
  description TEXT,
  
  -- Voting
  votes INT DEFAULT 0,
  status TEXT DEFAULT 'open', -- 'open', 'planned', 'shipped', 'wont_fix'
  
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW()
);

-- Community moderation log
CREATE TABLE IF NOT EXISTS moderation_log (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  moderator_id UUID REFERENCES users(id),
  
  action_type TEXT, -- 'warning', 'mute', 'ban', 'featured'
  reason TEXT,
  duration INT, -- hours (0 = permanent)
  
  created_at TIMESTAMP DEFAULT NOW(),
  lifted_at TIMESTAMP
);

-- Email campaign tracking
CREATE TABLE IF NOT EXISTS email_campaigns (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  campaign_name TEXT,
  email_type TEXT, -- 'welcome', 'daily_briefing', 'win_celebration', 'churn_prevention'
  
  sent_at TIMESTAMP,
  opened_at TIMESTAMP,
  clicked_at TIMESTAMP,
  
  conversion BOOLEAN DEFAULT FALSE,
  
  created_at TIMESTAMP DEFAULT NOW()
);

-- Learning path tracking
CREATE TABLE IF NOT EXISTS learning_progress (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
  
  path_type TEXT, -- 'beginner', 'intermediate', 'advanced'
  
  lessons_completed INT DEFAULT 0,
  total_lessons INT,
  quiz_average DECIMAL(3,2),
  
  path_started_at TIMESTAMP,
  path_completed_at TIMESTAMP,
  
  certification_earned BOOLEAN DEFAULT FALSE,
  certification_url TEXT,
  
  updated_at TIMESTAMP DEFAULT NOW(),
  UNIQUE(user_id, path_type)
);

-- Indexes for performance
CREATE INDEX idx_engagement_churn_risk ON user_engagement(churn_risk_score DESC);
CREATE INDEX idx_engagement_last_active ON user_engagement(last_active DESC);
CREATE INDEX idx_onboarding_stage ON onboarding_progress(stage);
CREATE INDEX idx_achievements_user ON achievements(user_id);
CREATE INDEX idx_leaderboard_rank ON leaderboard(global_rank);
CREATE INDEX idx_challenges_user_week ON daily_challenges(user_id, week_number);
CREATE INDEX idx_retention_alerts_type ON retention_alerts(alert_type);
CREATE INDEX idx_referrals_status ON referrals(status);
CREATE INDEX idx_moderation_user ON moderation_log(user_id);
CREATE INDEX idx_learning_progress_user ON learning_progress(user_id);

-- Enable RLS
ALTER TABLE user_engagement ENABLE ROW LEVEL SECURITY;
ALTER TABLE onboarding_progress ENABLE ROW LEVEL SECURITY;
ALTER TABLE achievements ENABLE ROW LEVEL SECURITY;
ALTER TABLE leaderboard ENABLE ROW LEVEL SECURITY;
ALTER TABLE daily_challenges ENABLE ROW LEVEL SECURITY;
ALTER TABLE support_tickets ENABLE ROW LEVEL SECURITY;
ALTER TABLE referrals ENABLE ROW LEVEL SECURITY;
ALTER TABLE retention_alerts ENABLE ROW LEVEL SECURITY;
ALTER TABLE learning_progress ENABLE ROW LEVEL SECURITY;

-- RLS Policies
CREATE POLICY "Users can read their own engagement" ON user_engagement
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can read their own progress" ON onboarding_progress
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can read their achievements" ON achievements
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can read their support tickets" ON support_tickets
  FOR SELECT USING (auth.uid() = user_id);

CREATE POLICY "Users can read leaderboard" ON leaderboard
  FOR SELECT USING (TRUE);

CREATE POLICY "Users can read their referrals" ON referrals
  FOR SELECT USING (auth.uid() = referrer_id OR auth.uid() = referred_id);
