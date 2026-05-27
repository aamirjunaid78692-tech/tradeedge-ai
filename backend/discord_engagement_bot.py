# Discord Bot - Bulletproof Engagement System
# Handles onboarding, daily value, support, gamification

import discord
from discord.ext import commands, tasks
import os
import logging
from datetime import datetime, timedelta
from supabase import create_client
import asyncio

logger = logging.getLogger(__name__)

supabase = create_client(os.getenv("SUPABASE_URL"), os.getenv("SUPABASE_ANON_KEY"))

class EngagementBot(commands.Cog):
    """Complete engagement system for Discord"""
    
    def __init__(self, bot):
        self.bot = bot
        self.daily_tasks.start()
    
    # ============ WELCOME SYSTEM ============
    
    @commands.Cog.listener()
    async def on_member_join(self, member):
        """New user joins Discord"""
        
        # Send welcome embed
        embed = discord.Embed(
            title="🚀 Welcome to TradeEdge AI!",
            description="You're joining 1,000+ traders using institutional-grade analysis.",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="Quick Setup (2 min)",
            value="1️⃣ Choose your focus below\n2️⃣ Get your first market briefing\n3️⃣ Join a setup discussion",
            inline=False
        )
        
        embed.set_footer(text="React below to choose your interest")
        
        # Create message with role buttons
        message = await member.send(embed=embed)
        
        # Add reactions for roles
        await message.add_reaction('🔴')  # Forex
        await message.add_reaction('🟡')  # Crypto
        await message.add_reaction('🟢')  # Stocks
        await message.add_reaction('🟠')  # Commodities
    
    @commands.Cog.listener()
    async def on_reaction_add(self, reaction, user):
        """Handle role selection"""
        
        if user.bot:
            return
        
        role_map = {
            '🔴': 'Forex Trader',
            '🟡': 'Crypto Trader',
            '🟢': 'Stock Investor',
            '🟠': 'Commodity Trader',
        }
        
        if str(reaction.emoji) in role_map:
            role_name = role_map[str(reaction.emoji)]
            guild = reaction.message.guild
            role = discord.utils.get(guild.roles, name=role_name)
            
            if role:
                await user.add_roles(role)
                
                # Send personalized welcome
                await user.send(f"✅ You're now a {role_name}!\n\nCheck #daily-briefing for today's setup.")
    
    # ============ DAILY CONTENT DELIVERY ============
    
    @tasks.loop(hours=24)
    async def daily_tasks(self):
        """Run daily at 6 AM IST"""
        
        # Get all channels
        channel = self.bot.get_channel(int(os.getenv("DISCORD_BRIEFING_CHANNEL")))
        
        if not channel:
            return
        
        # Generate daily briefing
        briefing = await self.generate_daily_briefing()
        
        # Post to Discord
        embed = discord.Embed(
            title="📊 Daily Market Briefing",
            description=briefing['summary'],
            color=discord.Color.gold()
        )
        
        embed.add_field(
            name="🟢 BULLISH",
            value=briefing['bullish'],
            inline=False
        )
        
        embed.add_field(
            name="🔴 BEARISH",
            value=briefing['bearish'],
            inline=False
        )
        
        embed.add_field(
            name="⏰ KEY CATALYSTS",
            value=briefing['catalysts'],
            inline=False
        )
        
        embed.add_field(
            name="🎯 SETUP TO WATCH",
            value=briefing['setup'],
            inline=False
        )
        
        embed.set_footer(text="React 🧵 for detailed discussion")
        
        message = await channel.send(embed=embed)
        
        # Add thread reaction
        await message.add_reaction('🧵')
    
    async def generate_daily_briefing(self) -> dict:
        """Generate briefing from market data"""
        
        # In production, fetch real data
        return {
            "summary": "Markets showing mixed signals as Fed speakers continue this week.",
            "bullish": "• USD weakening (DXY -0.3%)\n• QQQ forming BOS (tech strength)\n• Gold accumulation (central banks)",
            "bearish": "• Fed speakers risk (rate hike concerns)\n• Oil supply concerns (OPEC meeting)\n• Profit-taking in tech",
            "catalysts": "2 PM: Fed Reserve Minutes\n8 PM: Oil Inventory Data",
            "setup": "EUR/USD: 1.0920 BOS confirmed → Potential 1.0960\nJoin #forex-signals for analysis"
        }
    
    # ============ SUPPORT SYSTEM ============
    
    @commands.command()
    async def help_me(self, ctx, *, question):
        """Ask for help"""
        
        # Check FAQ first
        faq_response = await self.check_faq(question)
        
        if faq_response:
            embed = discord.Embed(
                title="✅ Found in FAQ",
                description=faq_response,
                color=discord.Color.green()
            )
            await ctx.send(embed=embed)
            return
        
        # Tag helpers
        helpers_role = discord.utils.get(ctx.guild.roles, name="Community Helpers")
        
        embed = discord.Embed(
            title="🤝 Question from a Trader",
            description=question,
            color=discord.Color.blue()
        )
        
        embed.set_footer(text="React ✅ to answer this question")
        
        message = await ctx.channel.send(f"{helpers_role.mention}", embed=embed)
        await message.add_reaction('✅')
        
        # Store in database for tracking
        supabase.table("support_tickets").insert({
            "user_id": str(ctx.author.id),
            "question": question,
            "status": "open",
            "created_at": datetime.utcnow().isoformat()
        }).execute()
    
    async def check_faq(self, question: str) -> str:
        """Check FAQ database"""
        
        faq = {
            "bos": "A Break of Structure (BOS) occurs when price breaks through a previous structure level...",
            "rr": "Risk/Reward ratio should be at least 1:2. Ideally 1:3 or better...",
            "stop": "Your stop loss should be placed just beyond recent structure level to invalidate setup...",
        }
        
        for keyword, answer in faq.items():
            if keyword.lower() in question.lower():
                return answer
        
        return None
    
    # ============ ACHIEVEMENTS & LEADERBOARD ============
    
    @commands.command()
    async def my_stats(self, ctx):
        """Get personal stats"""
        
        user_id = str(ctx.author.id)
        
        # Get from database
        engagement = supabase.table("user_engagement")\
            .select("*")\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        leaderboard = supabase.table("leaderboard")\
            .select("*")\
            .eq("user_id", user_id)\
            .single()\
            .execute()
        
        embed = discord.Embed(
            title=f"📊 {ctx.author.name}'s Stats",
            color=discord.Color.gold()
        )
        
        embed.add_field(
            name="📈 Activity",
            value=f"Posts: {engagement.data.get('posts_count', 0)}\nTrades: {engagement.data.get('trades_logged', 0)}\nHelps: {engagement.data.get('helps_given', 0)}",
            inline=False
        )
        
        embed.add_field(
            name="🏆 Ranking",
            value=f"Global Rank: #{leaderboard.data.get('global_rank', '?')}\nPoints: {leaderboard.data.get('total_points', 0)}",
            inline=False
        )
        
        embed.add_field(
            name="📊 Trading",
            value=f"Win Rate: {leaderboard.data.get('monthly_win_rate', 0)}%",
            inline=False
        )
        
        await ctx.send(embed=embed)
    
    @commands.command()
    async def leaderboard(self, ctx):
        """Get top 10 leaderboard"""
        
        top_users = supabase.table("leaderboard")\
            .select("*")\
            .order("global_rank", asc=True)\
            .limit(10)\
            .execute()
        
        embed = discord.Embed(
            title="🏆 Global Leaderboard",
            color=discord.Color.gold()
        )
        
        for rank, user in enumerate(top_users.data, 1):
            medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else f"#{rank}"
            
            embed.add_field(
                name=f"{medal} Trader #{rank}",
                value=f"Points: {user['total_points']} | Posts: {user['posts']} | Helps: {user['helps']}",
                inline=False
            )
        
        await ctx.send(embed=embed)

async def setup(bot):
    await bot.add_cog(EngagementBot(bot))
