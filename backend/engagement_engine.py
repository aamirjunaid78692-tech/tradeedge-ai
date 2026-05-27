import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Optional
from supabase import create_client
import anthropic
import os

logger = logging.getLogger(__name__)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_ANON_KEY"))
claude_client = anthropic.Anthropic(api_key=os.getenv("CLAUDE_API_KEY"))

# ============ ONBOARDING ENGINE ============

class OnboardingEngine:
    """Automate user onboarding and first-week activation"""
    
    async def welcome_new_user(self, user_id: str, email: str, username: str):
        """
        Execute complete welcome sequence for new user
        Minute 1: Welcome message
        Minute 5: Quick start guide
        Minute 15: First alert
        Hour 1: Preferences quiz
        Hour 4: First analysis
        Hour 24: Check-in
        """
        try:
            # Minute 1: Welcome
            await self.send_welcome_message(user_id)
            
            # Minute 5: Preferences quiz
            await asyncio.sleep(300)
            await self.send_preferences_quiz(user_id)
            
            # Minute 15: First value delivery
            await asyncio.sleep(600)
            await self.send_first_alert(user_id)
            
            # Hour 1: Personalization
            await asyncio.sleep(2700)
            preferences = await self.get_preferences(user_id)
            await self.send_personalized_content(user_id, preferences)
            
            # Hour 4: Educational content
            await asyncio.sleep(10800)
            await self.send_learning_path(user_id, preferences)
            
            logger.info(f"Onboarding sequence started for {user_id}")
        except Exception as e:
            logger.error(f"Error in onboarding: {str(e)}")
    
    async def send_welcome_message(self, user_id: str):
        """Send Discord welcome message"""
        message = f"""
        🚀 Welcome to TradeEdge AI!
        
        You're joining 1,000+ traders using institutional-grade analysis.
        
        Quick start (2 minutes):
        1. Choose your focus: Forex, Crypto, Stocks, or Commodities
        2. Get your first market briefing
        3. Join a setup discussion
        
        Let's get you set up! 👇
        """
        
        # Create Discord welcome message with role buttons
        # Implementation in Discord bot
        pass
    
    async def send_preferences_quiz(self, user_id: str):
        """Send interactive preferences quiz"""
        quiz = {
            "question_1": "What's your trading experience? (1-5)",
            "question_2": "Preferred market?",
            "question_3": "What's your main goal?",
            "question_4": "How much time daily?",
        }
        
        # Store responses and update user profile
        pass
    
    async def send_first_alert(self, user_id: str):
        """Send first real market alert"""
        # Get current market setup
        market_data = await self.get_current_setup()
        
        message = f"""
        📊 First Setup Alert - Real Market Opportunity
        
        {market_data['setup_details']}
        
        Entry: {market_data['entry']}
        Target: {market_data['target']}
        Stop: {market_data['stop']}
        
        This is the kind of analysis you'll get daily.
        
        [Log Trade] [Learn More]
        """
        
        await self.post_to_discord(user_id, message)
    
    async def send_personalized_content(self, user_id: str, preferences: dict):
        """Send content tailored to user preferences"""
        market = preferences.get('preferred_market', 'forex')
        
        content = f"""
        📚 Your Personalized Learning Path
        
        Based on your interest in {market}:
        
        Video 1: "How to Identify {market.upper()} Setups" (5 min)
        Video 2: "Risk Management Essentials" (8 min)
        Video 3: "Your First Trade Journal Entry" (3 min)
        
        [Start Learning]
        """
        
        await self.post_to_discord(user_id, content)
    
    async def send_learning_path(self, user_id: str, preferences: dict):
        """Send interactive learning path"""
        level = preferences.get('experience', 'beginner')
        
        # Update database
        supabase.table("learning_progress").insert({
            "user_id": user_id,
            "path_type": level,
            "total_lessons": 10 if level == 'beginner' else 15,
            "path_started_at": datetime.utcnow().isoformat()
        }).execute()

# ============ RETENTION ENGINE ============

class RetentionEngine:
    """Prevent churn through intelligent re-engagement"""
    
    async def daily_retention_check(self):
        """Run daily - check all users for churn risk"""
        
        # Users inactive 3+ days
        await self.check_inactive_users(days=3)
        
        # Users with losing streaks
        await self.check_losing_streaks()
        
        # Users not trading
        await self.check_no_trading_activity(days=7)
        
        # Users about to cancel
        await self.predict_churn()
    
    async def check_inactive_users(self, days: int):
        """Send re-engagement message to inactive users"""
        try:
            inactive_threshold = (datetime.utcnow() - timedelta(days=days)).isoformat()
            
            inactive_users = supabase.table("user_engagement")\
                .select("user_id")\
                .lt("last_active", inactive_threshold)\
                .execute()
            
            for user in inactive_users.data:
                # Get what they missed
                missed_data = await self.get_missed_content(user["user_id"])
                
                message = f"""
                👋 Hey, you've been missed!
                
                Here's what you missed in the last {days} days:
                ✅ EUR/USD BOS setup (+55 pips)
                ✅ NVDA thesis update (+5%)
                ✅ Gold hitting new highs
                
                Come back to catch today's setups:
                [Join Discord]
                """
                
                await self.send_personalized_message(user["user_id"], message)
                
                # Log retention attempt
                supabase.table("retention_alerts").insert({
                    "user_id": user["user_id"],
                    "alert_type": "inactive",
                    "severity": "low",
                    "reason": f"No activity for {days} days",
                    "action_taken": "message_sent"
                }).execute()
        except Exception as e:
            logger.error(f"Error checking inactive users: {str(e)}")
    
    async def check_losing_streaks(self):
        """Support users going through losses"""
        try:
            # Get recent trades
            trades = supabase.table("trades")\
                .select("user_id, profit_loss")\
                .gte("created_at", (datetime.utcnow() - timedelta(days=14)).isoformat())\
                .order("created_at", desc=True)\
                .limit(100)\
                .execute()
            
            # Group by user and check for losing streaks
            user_trades = {}
            for trade in trades.data:
                user_id = trade["user_id"]
                if user_id not in user_trades:
                    user_trades[user_id] = []
                user_trades[user_id].append(trade["profit_loss"])
            
            # Find users with 3+ losing trades
            for user_id, profits in user_trades.items():
                recent_5 = profits[:5]
                if sum(1 for p in recent_5 if p < 0) >= 3:
                    # Send support message
                    message = f"""
                    💪 Tough week? Let's talk.
                    
                    Last 5 trades: {len([p for p in recent_5 if p < 0])} losses
                    
                    This is NORMAL. Even pros have losing streaks.
                    
                    Options:
                    1. Review your strategy → [Chat]
                    2. Take a break → [FAQ: Psychology]
                    3. Talk to founder → [Book Call]
                    
                    You've got this! 💯
                    """
                    
                    await self.send_personalized_message(user_id, message)
                    
                    # Create retention alert
                    supabase.table("retention_alerts").insert({
                        "user_id": user_id,
                        "alert_type": "losing_streak",
                        "severity": "medium",
                        "reason": "3+ losses in last 14 days",
                        "action_taken": "support_message_sent"
                    }).execute()
        except Exception as e:
            logger.error(f"Error checking losing streaks: {str(e)}")
    
    async def check_no_trading_activity(self, days: int):
        """Check users who signed up but never traded"""
        try:
            lurkers = supabase.table("trades")\
                .select("user_id")\
                .gt("created_at", (datetime.utcnow() - timedelta(days=days)).isoformat())\
                .execute()
            
            if not lurkers.data:
                # Get all users and find non-traders
                all_users = supabase.table("users")\
                    .select("id")\
                    .execute()
                
                traders = {t["user_id"] for t in lurkers.data}
                
                for user in all_users.data:
                    if user["id"] not in traders:
                        # New user but no trades
                        message = f"""
                        🎯 Ready to log your first trade?
                        
                        You don't need to be perfect. Just:
                        1. Find a setup you like
                        2. Log entry/exit prices
                        3. Our AI analyzes it
                        
                        Your first setup: [EUR/USD BOS]
                        
                        [Log Trade] [Need Help?]
                        """
                        
                        await self.send_personalized_message(user["id"], message)
        except Exception as e:
            logger.error(f"Error checking no trading: {str(e)}")
    
    async def predict_churn(self):
        """ML model to predict who will churn"""
        try:
            # Get engagement scores
            all_users = supabase.table("user_engagement")\
                .select("*")\
                .execute()
            
            for user in all_users.data:
                # Simple churn prediction
                churn_risk = self.calculate_churn_risk(user)
                
                if churn_risk > 0.7:
                    # High churn risk
                    message = f"""
                    ⏰ Don't Go!
                    
                    We see you're thinking about canceling.
                    
                    Before you go:
                    ✅ Try Elite tier free for 7 days
                    ✅ Get 1-on-1 strategy review
                    ✅ Join live trading session
                    
                    [Claim Offer] or [Tell Us Why]
                    """
                    
                    await self.send_personalized_message(user["user_id"], message)
                    
                    # Update churn risk score
                    supabase.table("user_engagement")\
                        .update({"churn_risk_score": churn_risk})\
                        .eq("user_id", user["user_id"])\
                        .execute()
        except Exception as e:
            logger.error(f"Error predicting churn: {str(e)}")
    
    def calculate_churn_risk(self, user: dict) -> float:
        """Calculate churn risk (0-1 scale)"""
        risk = 0.0
        
        # Factors that increase churn risk
        if user['days_since_signup'] > 30 and user['engagement_score'] < 10:
            risk += 0.3  # Long-time low engagement
        
        if user['posts_count'] == 0 and user['trades_logged'] == 0:
            risk += 0.2  # Lurker
        
        if user['last_active'] < (datetime.utcnow() - timedelta(days=7)).isoformat():
            risk += 0.25  # Inactive week+
        
        return min(risk, 1.0)

# ============ GAMIFICATION ENGINE ============

class GamificationEngine:
    """Leaderboards, challenges, achievements"""
    
    async def daily_challenge_reset(self):
        """Reset daily challenges and track progress"""
        
        day_of_week = datetime.utcnow().weekday()
        week_number = datetime.utcnow().isocalendar()[1]
        
        # Different challenge per day
        challenges = {
            0: {"name": "BOS Master", "type": "bos_master", "required": 5},  # Monday
            1: {"name": "Earnings Expert", "type": "earnings_expert", "required": 3},
            2: {"name": "Helper of the Week", "type": "helper", "required": 10},
            3: {"name": "Journal Master", "type": "journal_master", "required": 10},
            # ...
        }
        
        challenge = challenges.get(day_of_week, {})
        
        # Get all active users
        users = supabase.table("users")\
            .select("id")\
            .execute()
        
        for user in users.data:
            supabase.table("daily_challenges").insert({
                "user_id": user["id"],
                "challenge_type": challenge.get("type"),
                "week_number": week_number,
                "required_actions": challenge.get("required"),
                "points_reward": challenge.get("required") * 10,
            }).execute()
    
    async def update_leaderboard(self):
        """Update global and monthly leaderboards"""
        try:
            # Get all users with engagement data
            users = supabase.table("user_engagement")\
                .select("*")\
                .execute()
            
            # Calculate scores
            user_scores = []
            for user in users.data:
                score = (
                    user['posts_count'] * 10 +
                    user['helps_given'] * 25 +
                    user['trades_logged'] * 5 +
                    user['comments_count'] * 2
                )
                user_scores.append({
                    "user_id": user['user_id'],
                    "score": score,
                    "posts": user['posts_count'],
                    "helps": user['helps_given']
                })
            
            # Sort and update
            sorted_scores = sorted(user_scores, key=lambda x: x['score'], reverse=True)
            
            for rank, user in enumerate(sorted_scores):
                supabase.table("leaderboard")\
                    .upsert({
                        "user_id": user["user_id"],
                        "total_points": user["score"],
                        "global_rank": rank + 1,
                    })\
                    .execute()
        except Exception as e:
            logger.error(f"Error updating leaderboard: {str(e)}")

# ============ SUPPORT ENGINE ============

class SupportEngine:
    """AI-powered support with community + bot + founder tiers"""
    
    async def handle_support_question(self, user_id: str, question: str):
        """Handle support question through all tiers"""
        
        # Tier 1: Bot - check FAQ
        faq_answer = await self.check_faq(question)
        
        if faq_answer:
            # Post FAQ response
            await self.post_support_answer(user_id, faq_answer, "bot")
            return
        
        # Tier 2: Community - tag helpers
        helpers = await self.find_relevant_helpers(question)
        
        if helpers:
            await self.notify_helpers(helpers, user_id, question)
            return
        
        # Tier 3: Founder - escalate
        await self.escalate_to_founder(user_id, question)
    
    async def check_faq(self, question: str) -> Optional[str]:
        """Check FAQ database"""
        # Top 50 FAQ entries
        faq_db = {
            "How do I identify a BOS?": "Break of Structure...",
            "What's a good RR ratio?": "1:2 is minimum, 1:3 is ideal...",
            # ... 50+ entries
        }
        
        # Simple keyword matching (in production, use semantic search)
        for faq_q, faq_a in faq_db.items():
            if any(word in question.lower() for word in faq_q.lower().split()):
                return faq_a
        
        return None
    
    async def find_relevant_helpers(self, question: str) -> list:
        """Find community helpers for this topic"""
        
        # Get helpers by expertise
        if "forex" in question.lower():
            expertise = "forex"
        elif "crypto" in question.lower():
            expertise = "crypto"
        else:
            expertise = "general"
        
        helpers = supabase.table("community_helpers")\
            .select("user_id")\
            .contains("expertise_areas", expertise)\
            .execute()
        
        return helpers.data
    
    async def notify_helpers(self, helpers: list, user_id: str, question: str):
        """Notify helpers about question"""
        for helper in helpers:
            message = f"""
            🤝 Someone needs your help!
            
            Question: {question[:100]}...
            
            Your expertise can help them.
            You'll earn 25 points + community recognition.
            
            [Answer]
            """
            
            await self.send_message(helper["user_id"], message)

# ============ REFERRAL ENGINE ============

class ReferralEngine:
    """Viral loop through user referrals"""
    
    async def create_referral_link(self, user_id: str) -> str:
        """Create unique referral link for user"""
        import uuid
        
        referral_code = str(uuid.uuid4())[:8].upper()
        referral_link = f"https://tradeedge.ai/ref/{referral_code}"
        
        supabase.table("referrals").insert({
            "referrer_id": user_id,
            "referral_link": referral_link,
            "referral_code": referral_code,
        }).execute()
        
        return referral_link
    
    async def track_referral_conversion(self, referral_code: str, referred_id: str):
        """Track when referred user joins"""
        
        # Update referral status
        supabase.table("referrals")\
            .update({
                "referred_id": referred_id,
                "status": "converted",
                "converted_at": datetime.utcnow().isoformat()
            })\
            .eq("referral_code", referral_code)\
            .execute()
    
    async def reward_referral(self, referral_code: str):
        """Issue rewards when referred user hits payment milestone"""
        
        # Get referral
        referral = supabase.table("referrals")\
            .select("*")\
            .eq("referral_code", referral_code)\
            .single()\
            .execute()
        
        if referral.data:
            referrer_id = referral.data["referrer_id"]
            referred_id = referral.data["referred_id"]
            
            # Both get 1 month free
            # Logic to apply discount
            pass
