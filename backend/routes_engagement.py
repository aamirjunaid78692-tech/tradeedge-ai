# Engagement retention system implementation

import logging
from fastapi import APIRouter, Depends, HTTPException
from datetime import datetime, timedelta
from typing import Optional
import os
from supabase import create_client
from pydantic import BaseModel

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/engagement", tags=["engagement"])

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_ANON_KEY"))

class UserProfile(BaseModel):
    preferred_market: str
    experience_level: str
    notification_preference: str

@router.post("/onboarding/preferences")
async def set_user_preferences(preferences: UserProfile, token: str = None):
    """Set user preferences during onboarding"""
    try:
        user_id = "user-123"  # From token
        
        supabase.table("onboarding_progress").update({
            "preferred_market": preferences.preferred_market,
            "trading_experience": preferences.experience_level,
            "notification_preference": preferences.notification_preference,
            "stage": 1,
        }).eq("user_id", user_id).execute()
        
        return {"status": "success", "message": "Preferences saved"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/dashboard")
async def get_engagement_dashboard(token: str = None):
    """Get user's engagement dashboard"""
    try:
        user_id = "user-123"  # From token
        
        # Get engagement data
        engagement = supabase.table("user_engagement")\
            .select("*")\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        # Get leaderboard rank
        leaderboard = supabase.table("leaderboard")\
            .select("*")\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        # Get achievements
        achievements = supabase.table("achievements")\
            .select("*")\
            .eq("user_id", user_id)\
            .execute()
        
        # Get active challenges
        challenges = supabase.table("daily_challenges")\
            .select("*")\
            .eq("user_id", user_id)\
            .eq("completed", False)\
            .execute()
        
        return {
            "status": "success",
            "engagement": engagement.data,
            "leaderboard": leaderboard.data,
            "achievements": achievements.data,
            "challenges": challenges.data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/leaderboard")
async def get_leaderboard(limit: int = 50):
    """Get global leaderboard"""
    try:
        leaderboard = supabase.table("leaderboard")\
            .select("*")\
            .order("global_rank", asc=True)\
            .limit(limit)\
            .execute()
        
        return {
            "status": "success",
            "leaderboard": leaderboard.data
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/support/ask")
async def ask_support_question(question: str, token: str = None):
    """Submit support question"""
    try:
        user_id = "user-123"  # From token
        
        # Create ticket
        ticket = supabase.table("support_tickets").insert({
            "user_id": user_id,
            "question": question,
            "status": "open",
            "created_at": datetime.utcnow().isoformat()
        }).execute()
        
        return {
            "status": "success",
            "ticket_id": ticket.data[0]["id"],
            "message": "Question received. Support team will respond within 1 hour."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/referral/link")
async def get_referral_link(token: str = None):
    """Get user's referral link"""
    try:
        user_id = "user-123"  # From token
        
        # Get or create referral link
        referral = supabase.table("referrals")\
            .select("referral_link")\
            .eq("referrer_id", user_id)\
            .single()\
            .execute()
        
        if not referral.data:
            # Create new referral
            import uuid
            ref_code = str(uuid.uuid4())[:8].upper()
            ref_link = f"https://tradeedge.ai/ref/{ref_code}"
            
            supabase.table("referrals").insert({
                "referrer_id": user_id,
                "referral_link": ref_link,
                "referral_code": ref_code,
                "status": "pending"
            }).execute()
            
            return {
                "status": "success",
                "referral_link": ref_link
            }
        
        return {
            "status": "success",
            "referral_link": referral.data["referral_link"]
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/referral/stats")
async def get_referral_stats(token: str = None):
    """Get referral performance stats"""
    try:
        user_id = "user-123"  # From token
        
        referrals = supabase.table("referrals")\
            .select("*")\
            .eq("referrer_id", user_id)\
            .execute()
        
        stats = {
            "total_sent": len(referrals.data),
            "conversions": len([r for r in referrals.data if r["status"] == "converted"]),
            "paid_tier_reached": len([r for r in referrals.data if r["status"] == "paid"]),
            "commission_earned": 0  # Calculate from rewards
        }
        
        return {
            "status": "success",
            "stats": stats
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/achievement/unlock")
async def unlock_achievement(achievement_name: str, token: str = None):
    """Log achievement unlock"""
    try:
        user_id = "user-123"  # From token
        
        # Get achievement points
        achievement_points = {
            "first_trade": 10,
            "3_day_streak": 50,
            "helped_trader": 25,
            "perfect_week": 100,
            "pro_member_30days": 50,
        }
        
        points = achievement_points.get(achievement_name, 0)
        
        # Create achievement
        supabase.table("achievements").insert({
            "user_id": user_id,
            "achievement_name": achievement_name,
            "points": points,
            "earned_at": datetime.utcnow().isoformat()
        }).execute()
        
        # Update leaderboard points
        current = supabase.table("leaderboard")\
            .select("total_points")\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        new_points = (current.data.get("total_points", 0) or 0) + points
        
        supabase.table("leaderboard").update({
            "total_points": new_points
        }).eq("user_id", user_id).execute()
        
        return {
            "status": "success",
            "achievement": achievement_name,
            "points_earned": points
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
