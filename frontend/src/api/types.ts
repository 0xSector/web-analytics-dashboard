export interface Mention {
  id: number;
  source_type: string;
  url: string;
  page_title: string | null;
  snippet: string | null;
  author: string | null;
  published_at: string | null;
  discovered_at: string;
  metadata: Record<string, string>;
  sentiment: { score: number; label: string } | null;
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
}

export interface MentionStats {
  total: number;
  by_source: Record<string, number>;
  by_date: { date: string; count: number }[];
  by_domain: { domain: string; count: number }[];
}

export interface SentimentDistribution {
  positive: number;
  neutral: number;
  negative: number;
  average_score: number;
  by_source: Record<string, Record<string, number>>;
}

export interface Backlink {
  id: number;
  url: string;
  page_title: string | null;
  snippet: string | null;
  discovered_at: string;
  source_type: string;
  domain: string;
  quality_score: number | null;
  category: string | null;
}

export interface BacklinkStats {
  total: number;
  top_domains: { domain: string; count: number }[];
  quality_distribution: Record<string, number>;
}

export interface CollectionRun {
  id: number;
  started_at: string;
  finished_at: string | null;
  status: string;
  total_new_items: number;
  error_message: string | null;
  phase?: string;
}

export interface DashboardSummary {
  total_mentions: number;
  new_this_week: number;
  unique_referrers: number;
  avg_sentiment: number;
  mentions_over_time: { date: string; count: number }[];
  top_referrers: { domain: string; count: number }[];
  source_breakdown: Record<string, number>;
  recent_mentions: Mention[];
}
