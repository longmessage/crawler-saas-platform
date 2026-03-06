"""
Billing Service - Stripe Integration
"""
import stripe
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from decimal import Decimal

from app.config.settings import settings
from app.database.db import AsyncSessionLocal
from app.models import User, BillingAccount, UsageRecord


class BillingService:
    """计费服务"""
    
    def __init__(self):
        stripe.api_key = settings.STRIPE_API_KEY if hasattr(settings, 'STRIPE_API_KEY') else None
    
    # ============ Plans ============
    PLANS = {
        "free": {
            "name": "Free",
            "price": 0,
            "interval": "month",
            "limits": {
                "crawlers": 3,
                "tasks_per_day": 100,
                "storage_mb": 100,
                "api_requests_per_minute": 10,
            },
            "features": {
                "basic_crawling": True,
                "ai_generator": False,
                "proxy_pool": False,
                "api_access": False,
                "priority_support": False,
            }
        },
        "basic": {
            "name": "Basic",
            "price": 29,
            "interval": "month",
            "limits": {
                "crawlers": 10,
                "tasks_per_day": 1000,
                "storage_mb": 1000,
                "api_requests_per_minute": 60,
            },
            "features": {
                "basic_crawling": True,
                "ai_generator": True,
                "proxy_pool": False,
                "api_access": False,
                "priority_support": False,
            }
        },
        "pro": {
            "name": "Pro",
            "price": 99,
            "interval": "month",
            "limits": {
                "crawlers": 50,
                "tasks_per_day": 10000,
                "storage_mb": 10000,
                "api_requests_per_minute": 300,
            },
            "features": {
                "basic_crawling": True,
                "ai_generator": True,
                "proxy_pool": True,
                "api_access": True,
                "priority_support": False,
            }
        },
        "enterprise": {
            "name": "Enterprise",
            "price": 499,
            "interval": "month",
            "limits": {
                "crawlers": -1,  # unlimited
                "tasks_per_day": -1,
                "storage_mb": 100000,
                "api_requests_per_minute": 1000,
            },
            "features": {
                "basic_crawling": True,
                "ai_generator": True,
                "proxy_pool": True,
                "api_access": True,
                "priority_support": True,
            }
        }
    }
    
    # ============ Pricing ============
    OVERAGE_PRICING = {
        "api_request": Decimal("0.001"),  # per request
        "storage_mb": Decimal("0.01"),      # per MB per month
        "compute_second": Decimal("0.01"), # per second
    }
    
    # ============ Stripe ============
    async def create_customer(self, user: User) -> str:
        """创建 Stripe 客户"""
        try:
            customer = stripe.Customer.create(
                email=user.email,
                name=user.full_name or user.username,
                metadata={
                    "user_id": str(user.id)
                }
            )
            return customer.id
        except stripe.error.StripeError as e:
            print(f"Stripe error: {e}")
            raise
    
    async def create_subscription(
        self,
        customer_id: str,
        plan_id: str
    ) -> Dict[str, Any]:
        """创建订阅"""
        plan = self.PLANS.get(plan_id)
        if not plan:
            raise ValueError(f"Invalid plan: {plan_id}")
        
        # 获取或创建产品
        product_id = await self._get_or_create_product(plan_id, plan["name"])
        
        # 获取价格
        price_id = await self._get_or_create_price(product_id, plan["price"], plan["interval"])
        
        # 创建订阅
        subscription = stripe.Subscription.create(
            customer=customer_id,
            items=[{"price": price_id}],
            metadata={"plan": plan_id}
        )
        
        return {
            "subscription_id": subscription.id,
            "status": subscription.status,
            "current_period_end": datetime.fromtimestamp(subscription.current_period_end)
        }
    
    async def cancel_subscription(self, subscription_id: str) -> bool:
        """取消订阅"""
        try:
            subscription = stripe.Subscription.modify(
                subscription_id,
                cancel_at_period_end=True
            )
            return True
        except stripe.error.StripeError:
            return False
    
    async def get_subscription(self, subscription_id: str) -> Dict[str, Any]:
        """获取订阅信息"""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            return {
                "status": subscription.status,
                "current_period_end": datetime.fromtimestamp(subscription.current_period_end),
                "plan": subscription.metadata.get("plan"),
            }
        except stripe.error.StripeError:
            return None
    
    async def create_checkout_session(
        self,
        customer_id: str,
        plan_id: str,
        success_url: str,
        cancel_url: str
    ) -> str:
        """创建 Checkout Session"""
        plan = self.PLANS.get(plan_id)
        if not plan:
            raise ValueError(f"Invalid plan: {plan_id}")
        
        product_id = await self._get_or_create_product(plan_id, plan["name"])
        price_id = await self._get_or_create_price(product_id, plan["price"], plan["interval"])
        
        session = stripe.checkout.Session.create(
            customer=customer_id,
            payment_method_types=["card"],
            line_items=[{
                "price": price_id,
                "quantity": 1,
            }],
            mode="subscription",
            success_url=success_url,
            cancel_url=cancel_url,
            metadata={"plan": plan_id}
        )
        
        return session.url
    
    async def create_portal_session(
        self,
        customer_id: str,
        return_url: str
    ) -> str:
        """创建客户门户会话"""
        session = stripe.billing_portal.Session.create(
            customer=customer_id,
            return_url=return_url
        )
        return session.url
    
    # ============ Usage Tracking ============
    async def record_usage(
        self,
        user_id: int,
        resource_type: str,
        quantity: int,
        cost: Decimal,
        reference_id: str = None
    ):
        """记录使用量"""
        async with AsyncSessionLocal() as db:
            record = UsageRecord(
                user_id=user_id,
                resource_type=resource_type,
                quantity=quantity,
                unit=self._get_unit(resource_type),
                cost=float(cost),
                reference_id=reference_id
            )
            db.add(record)
            await db.commit()
    
    async def get_usage_summary(
        self,
        user_id: int,
        period_start: datetime,
        period_end: datetime
    ) -> Dict[str, Any]:
        """获取使用摘要"""
        async with AsyncSessionLocal() as db:
            from sqlalchemy import select, func
            
            result = await db.execute(
                select(
                    UsageRecord.resource_type,
                    func.sum(UsageRecord.quantity).label("total_quantity"),
                    func.sum(UsageRecord.cost).label("total_cost")
                )
                .where(
                    UsageRecord.user_id == user_id,
                    UsageRecord.created_at >= period_start,
                    UsageRecord.created_at <= period_end
                )
                .group_by(UsageRecord.resource_type)
            )
            
            rows = result.all()
            usage = {}
            total_cost = Decimal(0)
            
            for row in rows:
                usage[row.resource_type] = {
                    "quantity": row.total_quantity,
                    "cost": float(row.total_cost)
                }
                total_cost += Decimal(str(row.total_cost))
            
            return {
                "period_start": period_start,
                "period_end": period_end,
                "usage": usage,
                "total_cost": float(total_cost)
            }
    
    # ============ Helpers ============
    async def _get_or_create_product(self, plan_id: str, name: str) -> str:
        """获取或创建产品"""
        # 简化实现
        return f"prod_{plan_id}"
    
    async def _get_or_create_price(
        self,
        product_id: str,
        price: float,
        interval: str
    ) -> str:
        """获取或创建价格"""
        if price == 0:
            return None  # Free plan
        # 简化实现
        return f"price_{product_id}_{interval}"
    
    def _get_unit(self, resource_type: str) -> str:
        units = {
            "api_request": "request",
            "storage": "mb",
            "compute": "second",
            "proxy": "request"
        }
        return units.get(resource_type, "unit")


# Singleton
billing_service = BillingService()
