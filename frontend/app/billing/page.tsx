'use client';

import { useState, useEffect } from 'react';
import { CreditCard, Check, X, Zap, Shield, Star, Loader2 } from 'lucide-react';
import { billingApi } from '@/lib/api';
import toast from 'react-hot-toast';

const plans = [
  {
    id: 'free',
    name: 'Free',
    price: 0,
    description: 'Perfect for testing',
    features: [
      { name: '3 Crawlers', included: true },
      { name: '100 tasks/day', included: true },
      { name: '100 MB storage', included: true },
      { name: 'AI Generator', included: false },
      { name: 'Proxy Pool', included: false },
      { name: 'API Access', included: false },
    ]
  },
  {
    id: 'basic',
    name: 'Basic',
    price: 29,
    description: 'For small teams',
    features: [
      { name: '10 Crawlers', included: true },
      { name: '1,000 tasks/day', included: true },
      { name: '1 GB storage', included: true },
      { name: 'AI Generator', included: true },
      { name: 'Proxy Pool', included: false },
      { name: 'API Access', included: false },
    ]
  },
  {
    id: 'pro',
    name: 'Pro',
    price: 99,
    description: 'Most popular',
    popular: true,
    features: [
      { name: '50 Crawlers', included: true },
      { name: '10,000 tasks/day', included: true },
      { name: '10 GB storage', included: true },
      { name: 'AI Generator', included: true },
      { name: 'Proxy Pool', included: true },
      { name: 'API Access', included: true },
    ]
  },
  {
    id: 'enterprise',
    name: 'Enterprise',
    price: 499,
    description: 'Unlimited power',
    features: [
      { name: 'Unlimited Crawlers', included: true },
      { name: 'Unlimited tasks', included: true },
      { name: '100 GB storage', included: true },
      { name: 'AI Generator', included: true },
      { name: 'Proxy Pool', included: true },
      { name: 'API Access', included: true },
      { name: 'Priority Support', included: true },
    ]
  }
];

export default function BillingPage() {
  const [currentPlan, setCurrentPlan] = useState('free');
  const [usage, setUsage] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [subscribing, setSubscribing] = useState<string | null>(null);

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      const [subRes, usageRes] = await Promise.all([
        billingApi.subscription(),
        billingApi.usage()
      ]);
      setCurrentPlan(subRes.data.plan || 'free');
      setUsage(usageRes.data);
    } catch (error) {
      console.error('Failed to load billing data');
    } finally {
      setLoading(false);
    }
  };

  const handleSubscribe = async (planId: string) => {
    if (planId === 'free') return;
    
    setSubscribing(planId);
    try {
      const response = await billingApi.createCheckoutSession(planId);
      window.location.href = response.data.checkout_url;
    } catch (error) {
      toast.error('Failed to create checkout session');
      setSubscribing(null);
    }
  };

  const handlePortal = async () => {
    try {
      const response = await fetch('/api/billing/portal', {
        headers: {
          'Authorization': `Bearer ${localStorage.getItem('access_token')}`
        }
      });
      const data = await response.json();
      if (data.portal_url) {
        window.location.href = data.portal_url;
      }
    } catch (error) {
      toast.error('Failed to open portal');
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <Loader2 className="w-8 h-8 animate-spin text-blue-600" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <CreditCard className="w-8 h-8 text-blue-600" />
              <span className="text-xl font-bold">Billing</span>
            </div>
            {currentPlan !== 'free' && (
              <button onClick={handlePortal} className="btn btn-secondary">
                Manage Subscription
              </button>
            )}
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Usage Stats */}
        {usage && (
          <div className="card mb-8">
            <h2 className="text-lg font-semibold mb-4">Current Usage</h2>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              <div>
                <p className="text-sm text-gray-500">Crawlers</p>
                <p className="text-2xl font-bold">
                  {usage.usage?.crawlers?.quantity || 0}
                  <span className="text-sm text-gray-400"> / {usage.limits?.crawlers === -1 ? '∞' : usage.limits?.crawlers}</span>
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Tasks Today</p>
                <p className="text-2xl font-bold">
                  {usage.usage?.tasks?.quantity || 0}
                  <span className="text-sm text-gray-400"> / {usage.limits?.tasks_per_day === -1 ? '∞' : usage.limits?.tasks_per_day}</span>
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Storage</p>
                <p className="text-2xl font-bold">
                  {usage.usage?.storage?.quantity || 0}
                  <span className="text-sm text-gray-400"> MB / {usage.limits?.storage_mb} MB</span>
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">API Requests</p>
                <p className="text-2xl font-bold">
                  {usage.usage?.api_request?.quantity || 0}
                  <span className="text-sm text-gray-400"> / {usage.limits?.api_requests_per_minute}/min</span>
                </p>
              </div>
            </div>
          </div>
        )}

        {/* Plans */}
        <div>
          <h2 className="text-2xl font-bold text-center mb-8">Choose Your Plan</h2>
          
          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {plans.map((plan) => (
              <div
                key={plan.id}
                className={`card relative ${
                  plan.popular ? 'ring-2 ring-blue-500' : ''
                }`}
              >
                {plan.popular && (
                  <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                    <span className="bg-blue-500 text-white text-xs px-3 py-1 rounded-full">
                      Most Popular
                    </span>
                  </div>
                )}
                
                <div className="text-center mb-4">
                  <h3 className="text-xl font-bold">{plan.name}</h3>
                  <p className="text-gray-500 text-sm">{plan.description}</p>
                </div>
                
                <div className="text-center mb-6">
                  <span className="text-4xl font-bold">${plan.price}</span>
                  <span className="text-gray-500">/month</span>
                </div>
                
                <ul className="space-y-3 mb-6">
                  {plan.features.map((feature, idx) => (
                    <li key={idx} className="flex items-center gap-2 text-sm">
                      {feature.included ? (
                        <Check className="w-4 h-4 text-green-500" />
                      ) : (
                        <X className="w-4 h-4 text-gray-300" />
                      )}
                      <span className={feature.included ? '' : 'text-gray-400'}>
                        {feature.name}
                      </span>
                    </li>
                  ))}
                </ul>
                
                <button
                  onClick={() => handleSubscribe(plan.id)}
                  disabled={currentPlan === plan.id || subscribing === plan.id}
                  className={`btn w-full ${
                    currentPlan === plan.id
                      ? 'bg-green-100 text-green-700 cursor-default'
                      : plan.popular
                      ? 'btn-primary'
                      : 'btn-secondary'
                  }`}
                >
                  {currentPlan === plan.id ? (
                    'Current Plan'
                  ) : subscribing === plan.id ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      Processing...
                    </>
                  ) : plan.price === 0 ? (
                    'Get Started'
                  ) : (
                    'Upgrade'
                  )}
                </button>
              </div>
            ))}
          </div>
        </div>

        {/* FAQ */}
        <div className="mt-16">
          <h2 className="text-2xl font-bold text-center mb-8">Frequently Asked Questions</h2>
          <div className="max-w-2xl mx-auto space-y-6">
            <div>
              <h3 className="font-semibold mb-2">Can I change plans later?</h3>
              <p className="text-gray-600">Yes, you can upgrade or downgrade your plan at any time. Changes take effect immediately.</p>
            </div>
            <div>
              <h3 className="font-semibold mb-2">What payment methods do you accept?</h3>
              <p className="text-gray-600">We accept all major credit cards through Stripe.</p>
            </div>
            <div>
              <h3 className="font-semibold mb-2">Is there a free trial?</h3>
              <p className="text-gray-600">Our Free plan lets you test the platform. Upgrade when you're ready!</p>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
