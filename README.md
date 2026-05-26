# TradeEdge AI

**India's First Institutional-Grade Financial Intelligence Platform for Retail Traders**

## 🎯 Mission

Close the information asymmetry between retail traders (₹500/month apps) and institutions (Bloomberg terminals, AI teams, quants). Give retail traders institutional-grade analytical power at ₹999/month.

## 🏗️ Architecture

### Frontend
- **Framework**: Next.js 14 + Tailwind CSS
- **Deployment**: Vercel
- **Features**: Trade journal dashboard, analytics, real-time alerts, sentiment tracking

### Backend
- **Framework**: FastAPI (Python)
- **Deployment**: Railway
- **Database**: Supabase (PostgreSQL + RLS)
- **AI Brain**: Claude API (Anthropic)

### Automation
- **Workflow Orchestration**: n8n
- **Telegram Bot**: Real-time alerts & daily briefings
- **Market Data**: Polygon.io, Alpha Vantage
- **News/Sentiment**: NewsAPI, Reddit API, Twitter/X API v2

## 📦 What's Built

✅ **AI Trade Journal** - Auto-generates structured post-trade analysis
✅ **Market Structure Scanner** - BOS, CHoCH, FVG detection
✅ **Sentiment Intelligence** - Real-time BERT sentiment on news/social
✅ **Strategy Alert System** - User-defined rules, 24/7 monitoring
✅ **Telegram Bot** - Daily briefings & instant alerts
✅ **Complete Database Schema** - PostgreSQL with RLS
✅ **Landing Page** - Hero + pricing + waitlist

## 🚀 Quick Start

### 1. Setup Environment

```bash
cp .env.example .env.local
# Fill in all API keys
```

### 2. Database

```bash
# Create Supabase project
# Run migration: database/migrations/001_initial_schema.sql
```

### 3. Backend

```bash
pip install -r requirements.txt
python -m backend.main
```

### 4. Frontend

```bash
npm install
npm run dev
# Open http://localhost:3000
```

### 5. Telegram Bot

```bash
python automation/telegram_bot.py
```

## 📊 Core Features

### AI Trade Journal
- Auto-analyzes entries using Claude
- Calculates RR ratios
- Flags mistakes
- Tracks setup performance
- Generates post-trade feedback

### Market Structure Scanner
- Real-time pattern detection
- BOS/CHoCH/FVG alerts
- Liquidity zone tracking
- User-defined rules engine
- Telegram/WhatsApp notifications

### Sentiment Intelligence
- BERT-based sentiment analysis
- News + Reddit + Twitter monitoring
- Aggregate sentiment scoring
- Macro divergence detection

### Analytics Dashboard
- Win rate tracking
- P&L calculations
- Best/worst trade analysis
- Setup performance breakdown
- 30/60/90-day analytics

## 💰 Pricing

- **Starter**: ₹499/month (journal + basic alerts)
- **Pro**: ₹999/month (all AI features) ⭐
- **Elite**: ₹2,999/month (AI coach + live calls)
- **Prop Challenge**: ₹5K-₹25K (one-time, repeatable)

## 🔄 Automation Rules

1. If a human has to do it manually, it is not finished
2. Every feature generates data that makes the next feature smarter
3. Every alert, analysis, recommendation must cite its source
4. Price anchor test: does this replace something that costs 10x more?
5. Every output must be shareable (viral loop)

## 📈 Growth Engine (Zero Paid Budget)

- **Twitter/X**: Daily AI trade analysis posts
- **Telegram**: Free daily market briefing (5 min value)
- **YouTube**: Weekly "AI caught this before price moved" videos
- **Reddit**: Answer questions in r/Forex, r/IndianStockMarket
- **LinkedIn**: Institutional angle positioning

## 📋 Milestones

- **Month 1**: Landing page + 500 Telegram members
- **Month 2**: AI Trade Journal MVP + 50 beta users
- **Month 3**: First paying users, ₹50K MRR
- **Month 6**: 200 paid users, ₹2L MRR
- **Month 12**: 1,000 users + prop firm beta, ₹10L MRR
- **Year 2**: 10,000 users, ₹1Cr MRR
- **Year 3**: Series A, $10M valuation

## 🛠️ Tech Stack

- **Frontend**: Next.js 14, TypeScript, Tailwind CSS, shadcn/ui
- **Backend**: FastAPI, Python, Pydantic
- **Database**: Supabase (PostgreSQL, Auth, Realtime)
- **AI**: Claude API (Anthropic)
- **ML**: Fine-tuned BERT, Custom transformers
- **Market Data**: Polygon.io, Alpha Vantage, CoinGecko
- **Alerts**: Telegram API, WhatsApp Business API
- **Payments**: Razorpay (India), Stripe (global)
- **Deployment**: Vercel (frontend), Railway (backend), Supabase cloud
- **Automation**: n8n (self-hosted or cloud)

## 📝 Contributing

This is a foundational MVP. All code is production-ready and can be deployed immediately.

## 📄 License

TBD - Proprietary

---

**Built for traders. By a trader. 📈**
