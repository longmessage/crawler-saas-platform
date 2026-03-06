"""
API - Billing Routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timedelta

from app.database.db import get_db
from app.config.security import get_current_active_user
from app.models import User
from app.models import BillingAccount
from app.services.billing_service import billing_service, BillingService

router = APIRouter(prefix="/billing", tags=["Billing"])


@router.get("/plans")
async def list_plans():
    """列出所有订阅计划"""
    plans = []
    for plan_id, plan in BillingService.PLANS.items():
        plans.append({
            "id": plan_id,
            "name": plan["name"],
            "price": plan["price"],
            "interval": plan["interval"],
            "limits": plan["limits"],
            "features": plan["features"]
        })
    return plans


@router.get("/subscription")
async def get_subscription(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取当前订阅"""
    result = await db.execute(
        select(BillingAccount).where(BillingAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()
    
    if not account or not account.stripe_subscription_id:
        return {
            "plan": "free",
            "status": "inactive",
            "current_period_start": None,
            "current_period_end": None
        }
    
    subscription = await billing_service.get_subscription(account.stripe_subscription_id)
    
    if not subscription:
        return {
            "plan": "free",
            "status": "inactive",
            "current_period_start": None,
            "current_period_end": None
        }
    
    return {
        "plan": subscription.get("plan", "free"),
        "status": subscription["status"],
        "current_period_start": datetime.utcnow(),
        "current_period_end": subscription["current_period_end"]
    }


@router.post("/checkout")
async def create_checkout(
    plan_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """创建 Stripe Checkout 会话"""
    # 获取或创建 billing account
    result = await db.execute(
        select(BillingAccount).where(BillingAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()
    
    if not account:
        # 创建 customer
        customer_id = await billing_service.create_customer(current_user)
        
        account = BillingAccount(
            user_id=current_user.id,
            stripe_customer_id=customer_id,
            plan=plan_id
        )
        db.add(account)
        await db.commit()
        await db.refresh(account)
    
    # 创建 checkout session
    try:
        checkout_url = await billing_service.create_checkout_session(
            customer_id=account.stripe_customer_id,
            plan_id=plan_id,
            success_url=f"{settings.CORS_ORIGINS[0]}/billing?success=true",
            cancel_url=f"{settings.CORS_ORIGINS[0]}/billing?cancelled=true"
        )
        return {"checkout_url": checkout_url}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.post("/portal")
async def create_portal_session(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """创建客户门户会话"""
    result = await db.execute(
        select(BillingAccount).where(BillingAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()
    
    if not account or not account.stripe_customer_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No billing account found"
        )
    
    portal_url = await billing_service.create_portal_session(
        customer_id=account.stripe_customer_id,
        return_url=f"{settings.CORS_ORIGINS[0]}/billing"
    )
    
    return {"portal_url": portal_url}


@router.get("/usage")
async def get_usage(
    period: str = "current",  # current, last_month, custom
    start_date: str = None,
    end_date: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取使用量统计"""
    now = datetime.utcnow()
    
    if period == "current":
        # 当前账单周期
        period_start = now.replace(day=1)
        if period_start.month == 12:
            period_end = period_start.replace(year=period_start.year + 1, month=1)
        else:
            period_end = period_start.replace(month=period_start.month + 1)
    elif period == "last_month":
        first_of_this_month = now.replace(day=1)
        period_end = first_of_this_month
        if first_of_this_month.month == 1:
            period_start = first_of_this_month.replace(year=first_of_this_month.year - 1, month=12)
        else:
            period_start = first_of_this_month.replace(month=first_of_this_month.month - 1)
    else:
        try:
            period_start = datetime.fromisoformat(start_date)
            period_end = datetime.fromisoformat(end_date)
        except:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid date format"
            )
    
    usage = await billing_service.get_usage_summary(
        user_id=current_user.id,
        period_start=period_start,
        period_end=period_end
    )
    
    # 添加配额信息
    result = await db.execute(
        select(BillingAccount).where(BillingAccount.user_id == current_user.id)
    )
    account = result.scalar_one_or_none()
    plan = account.plan if account else "free"
    
    plan_limits = BillingService.PLANS.get(plan, BillingService.PLANS["free"])["limits"]
    
    return {
        "plan": plan,
        "period": {
            "start": period_start,
            "end": period_end
        },
        "usage": usage["usage"],
        "limits": plan_limits,
        "total_cost": usage["total_cost"]
    }


@router.post("/webhook")
async def stripe_webhook(
    payload: dict,
    db: AsyncSession = Depends(get_db)
):
    """Stripe Webhook 处理"""
    # 验证 webhook 签名
    # event = stripe.Webhook.construct_event(...)
    
    event_type = payload.get("type")
    event_data = payload.get("data", {}).get("object", {})
    
    if event_type == "checkout.session.completed":
        # 处理订阅成功
        customer_id = event_data.get("customer")
        subscription_id = event_data.get("subscription")
        
        result = await db.execute(
            select(BillingAccount).where(BillingAccount.stripe_customer_id == customer_id)
        )
        account = result.scalar_one_or_none()
        
        if account:
            account.stripe_subscription_id = subscription_id
            account.status = "active"
            await db.commit()
    
    elif event_type == "customer.subscription.deleted":
        # 处理订阅取消
        subscription_id = event_data.get("id")
        
        result = await db.execute(
            select(BillingAccount).where(BillingAccount.stripe_subscription_id == subscription_id)
        )
        account = result.scalar_one_or_none()
        
        if account:
            account.status = "cancelled"
            account.plan = "free"
            await db.commit()
    
    elif event_type == "invoice.payment_failed":
        # 处理支付失败
        customer_id = event_data.get("customer")
        
        result = await db.execute(
            select(BillingAccount).where(BillingAccount.stripe_customer_id == customer_id)
        )
        account = result.scalar_one_or_none()
        
        if account:
            account.status = "past_due"
            await db.commit()
    
    return {"status": "processed"}
