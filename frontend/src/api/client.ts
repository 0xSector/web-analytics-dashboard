import axios from 'axios';
import type {
  DashboardSummary,
  PaginatedResponse,
  Mention,
  MentionStats,
  SentimentDistribution,
  Backlink,
  BacklinkStats,
  CollectionRun,
} from './types';

const api = axios.create({
  baseURL: '/api',
  timeout: 30000,
});

// Dashboard
export const fetchDashboardSummary = () =>
  api.get<DashboardSummary>('/dashboard/summary').then(r => r.data);

// Mentions
export const fetchMentions = (params: Record<string, string | number>) =>
  api.get<PaginatedResponse<Mention>>('/mentions', { params }).then(r => r.data);

export const fetchMentionStats = () =>
  api.get<MentionStats>('/mentions/stats').then(r => r.data);

export const fetchSentiment = () =>
  api.get<SentimentDistribution>('/mentions/sentiment').then(r => r.data);

// Backlinks
export const fetchBacklinks = (params: Record<string, string | number>) =>
  api.get<PaginatedResponse<Backlink>>('/backlinks', { params }).then(r => r.data);

export const fetchBacklinkStats = () =>
  api.get<BacklinkStats>('/backlinks/stats').then(r => r.data);

// Collection
export const triggerCollection = () =>
  api.post<{ run_id: number; status: string }>('/collect').then(r => r.data);

export const fetchCollectionStatus = (runId: number) =>
  api.get<CollectionRun>(`/collect/status/${runId}`).then(r => r.data);

export const fetchCollectionHistory = () =>
  api.get<CollectionRun[]>('/collect/history').then(r => r.data);
