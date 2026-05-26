'use client';

import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { ArrowRight, BarChart3, Brain, Zap, TrendingUp, Shield, AlertCircle } from 'lucide-react';
import Link from 'next/link';
import { useState } from 'react';

export default function Home() {
  const [email, setEmail] = useState('');
  const [subscribed, setSubscribed] = useState(false);

  const handleWaitlist = async () => {
    if (!email) return;
    try {
      const response = await fetch('/api/waitlist', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email })
      });
      if (response.ok) {
        setSubscribed(true);
        setEmail('');
      }
    } catch (error) {
      console.error('Error:', error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-950 via-slate-900 to-slate-950">
      {/* Navigation */}
      <nav className="flex justify-between items-center px-8 py-6 border-b border-slate-800">
        <h1 className="text-2xl font-bold text-white">TradeEdge AI</h1>
        <Link href="/auth/login">
          <Button variant="outline" className="border-slate-700 text-white hover:bg-slate-800">
            Sign In
          </Button>
        </Link>
      </nav>

      {/* Hero */}
      <section className="px-8 py-20 text-center max-w-5xl mx-auto">
        <div className="mb-6 inline-block px-4 py-2 bg-blue-500/10 border border-blue-500/30 rounded-full">
          <p className="text-sm text-blue-400">🚀 India's First Institutional-Grade Trading AI</p>
        </div>

        <h2 className="text-5xl md:text-6xl font-bold text-white mb-6 leading-tight">
          Give Your Trades<br />
          <span className="bg-gradient-to-r from-blue-400 to-cyan-400 bg-clip-text text-transparent">
            Institutional Intelligence
          </span>
        </h2>

        <p className="text-xl text-gray-400 mb-8 max-w-2xl mx-auto">
          In 2026, 95% of retail traders lose money. Not because they lack skill — because they fight algorithms with hand tools. TradeEdge AI gives you the analytical power of a 10-person hedge fund research team. Automatically. 24/7. At ₹999/month.
        </p>

        {/* Waitlist Form */}
        <div className="flex gap-2 max-w-md mx-auto mb-12">
          <Input
            placeholder="your@email.com"
            type="email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="bg-slate-800 border-slate-700 text-white placeholder:text-gray-500"
          />
          <Button 
            onClick={handleWaitlist}
            className="bg-blue-600 hover:bg-blue-700 text-white px-8"
          >
            {subscribed ? '✓ Joined' : 'Join Waitlist'}
          </Button>
        </div>

        {subscribed && (
          <p className="text-green-400 text-sm mb-8">
            ✓ You're on the waitlist! We'll notify you when beta launches.
          </p>
        )}
      </section>

      {/* Features */}
      <section className="px-8 py-16">
        <div className="max-w-5xl mx-auto">
          <h3 className="text-3xl font-bold text-white mb-12 text-center">What You Get</h3>
          
          <div className="grid md:grid-cols-2 gap-6">
            <Card className="bg-slate-800 border-slate-700 hover:border-blue-500/50 transition">
              <CardContent className="pt-6">
                <div className="flex gap-4">
                  <Brain className="w-8 h-8 text-blue-400 flex-shrink-0" />
                  <div>
                    <h4 className="font-bold text-white mb-2">AI Trade Journal</h4>
                    <p className="text-sm text-gray-400">
                      Auto-analyzes every trade. Identifies patterns. Flags mistakes. Tracks what actually works.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-slate-800 border-slate-700 hover:border-blue-500/50 transition">
              <CardContent className="pt-6">
                <div className="flex gap-4">
                  <Zap className="w-8 h-8 text-yellow-400 flex-shrink-0" />
                  <div>
                    <h4 className="font-bold text-white mb-2">Market Structure Scanner</h4>
                    <p className="text-sm text-gray-400">
                      Real-time BOS, CHoCH, FVG detection. Alerts for your specific setups.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-slate-800 border-slate-700 hover:border-blue-500/50 transition">
              <CardContent className="pt-6">
                <div className="flex gap-4">
                  <BarChart3 className="w-8 h-8 text-purple-400 flex-shrink-0" />
                  <div>
                    <h4 className="font-bold text-white mb-2">Sentiment Intelligence</h4>
                    <p className="text-sm text-gray-400">
                      BERT-powered sentiment model. Real-time news, Reddit, Twitter analysis.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="bg-slate-800 border-slate-700 hover:border-blue-500/50 transition">
              <CardContent className="pt-6">
                <div className="flex gap-4">
                  <Shield className="w-8 h-8 text-green-400 flex-shrink-0" />
                  <div>
                    <h4 className="font-bold text-white mb-2">Strategy Alert System</h4>
                    <p className="text-sm text-gray-400">
                      Define your rules. AI monitors 24/7. Instant alerts when conditions match.
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section className="px-8 py-16 bg-slate-900/50">
        <div className="max-w-5xl mx-auto">
          <h3 className="text-3xl font-bold text-white mb-12 text-center">Simple Pricing</h3>
          
          <div className="grid md:grid-cols-3 gap-6">
            <Card className="bg-slate-800 border-slate-700">
              <CardContent className="pt-6 space-y-6">
                <div>
                  <h4 className="text-xl font-bold text-white">Starter</h4>
                  <p className="text-sm text-gray-400">For new traders</p>
                </div>
                <div>
                  <p className="text-3xl font-bold text-white">₹499<span className="text-lg text-gray-400">/mo</span></p>
                </div>
                <ul className="space-y-2 text-sm text-gray-400">
                  <li>✓ AI Trade Journal</li>
                  <li>✓ Basic alerts</li>
                </ul>
                <Button variant="outline" className="w-full">Get Started</Button>
              </CardContent>
            </Card>

            <Card className="bg-gradient-to-b from-blue-500/10 to-slate-800 border-blue-500/50 md:scale-105">
              <CardContent className="pt-6 space-y-6">
                <div className="flex justify-between items-start">
                  <div>
                    <h4 className="text-xl font-bold text-white">Pro</h4>
                    <p className="text-sm text-blue-400">Most Popular</p>
                  </div>
                </div>
                <div>
                  <p className="text-3xl font-bold text-white">₹999<span className="text-lg text-gray-400">/mo</span></p>
                </div>
                <ul className="space-y-2 text-sm text-gray-400">
                  <li>✓ Everything in Starter</li>
                  <li>✓ Sentiment Intelligence</li>
                  <li>✓ 24/7 Strategy Alerts</li>
                </ul>
                <Button className="w-full bg-blue-600 hover:bg-blue-700">Start Free Trial</Button>
              </CardContent>
            </Card>

            <Card className="bg-slate-800 border-slate-700">
              <CardContent className="pt-6 space-y-6">
                <div>
                  <h4 className="text-xl font-bold text-white">Elite</h4>
                  <p className="text-sm text-gray-400">For serious traders</p>
                </div>
                <div>
                  <p className="text-3xl font-bold text-white">₹2,999<span className="text-lg text-gray-400">/mo</span></p>
                </div>
                <ul className="space-y-2 text-sm text-gray-400">
                  <li>✓ Everything in Pro</li>
                  <li>✓ AI Strategy Coach</li>
                  <li>✓ Weekly Live Calls</li>
                </ul>
                <Button variant="outline" className="w-full">Contact Sales</Button>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-slate-800 px-8 py-8 text-center text-sm text-gray-600">
        <p>Built for traders. By a trader.</p>
        <p className="mt-2">© 2026 TradeEdge AI. All rights reserved.</p>
      </footer>
    </div>
  );
}
