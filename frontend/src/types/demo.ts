
export interface DemoCatalogStatus {
  max_products: number;
  current_products: number;
  protected_skus: string[];
}

export interface DemoAIStatus {
  daily_limit: number;
  used_today: number;
  remaining_today: number;
  reset_timezone: 'UTC';
}

export interface DemoStatusResponse {
  demo_mode: boolean;
  catalog: DemoCatalogStatus | null;
  ai: DemoAIStatus | null;
}
