"""
Pydantic Schemas - Request/Response Models
"""
from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, EmailStr, Field, ConfigDict
from enum import Enum


# ============ Enums ============
class UserRole(str, Enum):
    ADMIN = "admin"
    ENTERPRISE = "enterprise"
    USER = "user"
    FREE_TIER = "free_tier"


class TaskStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class CrawlerType(str, Enum):
    GENERIC = "generic"
    ECOMMERCE = "ecommerce"
    NEWS = "news"
    SOCIAL = "social"
    CUSTOM = "custom"


# ============ User Schemas ============
class UserBase(BaseModel):
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: Optional[str] = None


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None


class UserResponse(UserBase):
    id: int
    role: UserRole
    is_active: bool
    is_verified: bool
    plan: str
    quota_crawlers: int
    quota_tasks_per_day: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefresh(BaseModel):
    refresh_token: str


# ============ Project Schemas ============
class ProjectBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    default_headers: Optional[dict] = None
    default_cookies: Optional[dict] = None


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    is_active: Optional[bool] = None
    default_headers: Optional[dict] = None
    default_cookies: Optional[dict] = None


class ProjectResponse(ProjectBase):
    id: int
    user_id: int
    is_active: bool
    crawler_count: int = 0
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class ProjectListResponse(BaseModel):
    items: List[ProjectResponse]
    total: int
    page: int
    page_size: int


# ============ Crawler Schemas ============
class SelectorSchema(BaseModel):
    field_name: str
    selector: str
    attribute: Optional[str] = None  # text, href, src, etc.
    multiple: bool = False


class CrawlerBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    crawler_type: CrawlerType = CrawlerType.GENERIC
    start_url: str
    allowed_domains: Optional[List[str]] = None
    deny_domains: Optional[List[str]] = None
    selectors: Optional[List[SelectorSchema]] = None
    selector_type: str = "xpath"
    pagination_type: Optional[str] = None
    pagination_selector: Optional[str] = None
    max_pages: int = 10
    render_javascript: bool = False
    wait_for_selector: Optional[str] = None
    wait_for_timeout: int = 5000
    use_proxy: bool = False
    requests_per_second: float = 1.0
    concurrent_requests: int = 1


class CrawlerCreate(CrawlerBase):
    project_id: int


class CrawlerUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    selectors: Optional[List[SelectorSchema]] = None
    is_active: Optional[bool] = None
    requests_per_second: Optional[float] = None


class CrawlerResponse(CrawlerBase):
    id: int
    project_id: int
    user_id: int
    is_active: bool
    ai_generated: bool
    last_run: Optional[datetime]
    total_runs: int
    total_items: int
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class CrawlerListResponse(BaseModel):
    items: List[CrawlerResponse]
    total: int
    page: int
    page_size: int


# ============ Task Schemas ============
class TaskCreate(BaseModel):
    crawler_id: int
    task_type: str = "onetime"
    schedule_type: Optional[str] = None
    schedule_config: Optional[dict] = None


class TaskResponse(BaseModel):
    id: int
    crawler_id: int
    user_id: int
    task_type: str
    status: TaskStatus
    items_scraped: int
    pages_crawled: int
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    duration_seconds: Optional[int]
    errors: Optional[dict]
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class TaskListResponse(BaseModel):
    items: List[TaskResponse]
    total: int
    page: int
    page_size: int


# ============ Dataset Schemas ============
class DatasetResponse(BaseModel):
    id: int
    crawler_id: int
    task_id: Optional[int]
    user_id: int
    name: str
    description: Optional[str]
    storage_type: str
    storage_path: Optional[str]
    file_size_mb: float
    row_count: int
    format: str
    is_processed: bool
    is_indexed: bool
    created_at: datetime
    
    model_config = ConfigDict(from_attributes=True)


class DatasetListResponse(BaseModel):
    items: List[DatasetResponse]
    total: int
    page: int
    page_size: int


class DatasetDataResponse(BaseModel):
    data: List[dict]
    total: int
    page: int
    page_size: int
    has_more: bool


# ============ Billing Schemas ============
class PlanResponse(BaseModel):
    id: str
    name: str
    price: float
    interval: str  # month, year
    features: dict
    limits: dict


class UsageResponse(BaseModel):
    resource_type: str
    quantity: int
    unit: str
    cost: float
    period_start: datetime
    period_end: datetime


class SubscriptionResponse(BaseModel):
    plan: str
    status: str
    current_period_start: datetime
    current_period_end: datetime


# ============ AI Crawler Schemas ============
class AICrawlerRequest(BaseModel):
    url: str
    description: str  # "Extract product name, price, and reviews"
    sample_fields: Optional[List[str]] = None


class AICrawlerResponse(BaseModel):
    crawler: CrawlerResponse
    selectors: List[SelectorSchema]
    confidence: float


# ============ Health & Status ============
class HealthResponse(BaseModel):
    status: str
    version: str
    timestamp: datetime
    services: dict


class StatsResponse(BaseModel):
    total_users: int
    total_crawlers: int
    total_tasks: int
    total_items_scraped: int
    active_tasks: int
