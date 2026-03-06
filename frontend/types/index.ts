/**
 * TypeScript Types for Crawler SaaS Platform
 */

export type UserRole = 'admin' | 'enterprise' | 'user' | 'free_tier';

export interface User {
  id: number;
  email: string;
  username: string;
  full_name?: string;
  role: UserRole;
  is_active: boolean;
  is_verified: boolean;
  plan: string;
  quota_crawlers: number;
  quota_tasks_per_day: number;
  created_at: string;
}

export interface Project {
  id: number;
  user_id: number;
  name: string;
  description?: string;
  is_active: boolean;
  crawler_count: number;
  created_at: string;
}

export type CrawlerType = 'generic' | 'ecommerce' | 'news' | 'social' | 'custom';

export interface SelectorSchema {
  field_name: string;
  selector: string;
  attribute?: string;
  multiple: boolean;
}

export interface Crawler {
  id: number;
  project_id: number;
  user_id: number;
  name: string;
  description?: string;
  crawler_type: CrawlerType;
  start_url: string;
  allowed_domains?: string[];
  deny_domains?: string[];
  selectors?: SelectorSchema[];
  selector_type: 'xpath' | 'css';
  pagination_type?: string;
  pagination_selector?: string;
  max_pages: number;
  render_javascript: boolean;
  wait_for_selector?: string;
  wait_for_timeout: number;
  use_proxy: boolean;
  requests_per_second: number;
  concurrent_requests: number;
  is_active: boolean;
  ai_generated: boolean;
  last_run?: string;
  total_runs: number;
  total_items: number;
  created_at: string;
}

export type TaskStatus = 'pending' | 'running' | 'completed' | 'failed' | 'cancelled';

export interface CrawlTask {
  id: number;
  crawler_id: number;
  user_id: number;
  task_type: string;
  status: TaskStatus;
  items_scraped: number;
  pages_crawled: number;
  started_at?: string;
  completed_at?: string;
  duration_seconds?: number;
  errors?: Record<string, any>;
  created_at: string;
}

export interface Dataset {
  id: number;
  crawler_id: number;
  task_id?: number;
  user_id: number;
  name: string;
  description?: string;
  storage_type: string;
  storage_path?: string;
  file_size_mb: number;
  row_count: number;
  format: string;
  is_processed: boolean;
  is_indexed: boolean;
  created_at: string;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface Token {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

// Dashboard Stats
export interface DashboardStats {
  total_crawlers: number;
  active_crawlers: number;
  total_tasks: number;
  running_tasks: number;
  completed_tasks: number;
  total_items_scraped: number;
  storage_used_mb: number;
  api_requests_today: number;
}

// Plan
export interface Plan {
  id: string;
  name: string;
  price: number;
  interval: string;
  features: Record<string, boolean>;
  limits: {
    crawlers: number;
    tasks_per_day: number;
    storage_mb: number;
    api_requests_per_minute: number;
  };
}

// Billing
export interface Subscription {
  plan: string;
  status: string;
  current_period_start: string;
  current_period_end: string;
}

export interface UsageRecord {
  resource_type: string;
  quantity: number;
  unit: string;
  cost: number;
  period_start: string;
  period_end: string;
}
