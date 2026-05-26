# TradeEdge AI - Complete Deployment Guide

## 1. Database Setup (Supabase)

```bash
# Create new Supabase project at supabase.com
# Navigate to SQL Editor
# Copy entire content from: database/migrations/001_initial_schema.sql
# Execute the migration
```

## 2. Backend Deployment (Railway)

```bash
# Create Railway project
# Connect GitHub repo
# Add environment variables in Railway dashboard:
# SUPABASE_URL, SUPABASE_ANON_KEY, CLAUDE_API_KEY, POLYGON_API_KEY, NEWS_API_KEY, TELEGRAM_BOT_TOKEN

# Deploy: railway deploy
# Backend URL: https://your-railway-app.railway.app
```

## 3. Frontend Deployment (Vercel)

```bash
# Create Vercel project from GitHub
# Add environment variables:
# NEXT_PUBLIC_API_URL=https://your-railway-app.railway.app
# NEXT_PUBLIC_SUPABASE_URL=your-supabase-url
# NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key

# Deploy: vercel deploy
# Frontend URL: https://your-app.vercel.app
```

## 4. Telegram Bot Setup

```bash
# Create bot: @BotFather on Telegram
# Get token
# Add to .env: TELEGRAM_BOT_TOKEN

# Deploy bot (Railway container):
# railway run python automation/telegram_bot.py
```

## 5. Production Checklist

- [ ] Enable HTTPS on all endpoints
- [ ] Enable RLS policies in Supabase
- [ ] Set up database backups
- [ ] Test payment flow with Razorpay
- [ ] Verify Telegram alerts working
- [ ] Set up error logging (Sentry)
- [ ] Enable rate limiting on API
- [ ] Test all features end-to-end

## 6. Launch Sequence

Day 1: Landing page + waitlist
Day 2: Telegram community (free daily briefing)
Day 3: Beta access (Trade Journal + Scanner)
Week 2: Sentiment + Alerts live
Week 3: Pro tier available
Month 1: Target 100+ paid users
