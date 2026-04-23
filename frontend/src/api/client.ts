import axios from 'axios';
import type {
  PiiSettings,
  PiiSettingsUpdate,
  CustomRule,
  LlmEndpoint,
  EndpointTestResult,
  StatsResponse,
  StatsHistoryItem,
  LogsResponse,
  LogEntry,
  AnonymizeResponse,
  PlaygroundChatResponse,
} from '../types';

const api = axios.create({
  baseURL: '/api/v1',
  headers: { 'Content-Type': 'application/json' },
});

// --- Stats ---

export async function fetchStats(): Promise<StatsResponse> {
  const { data } = await api.get<StatsResponse>('/stats');
  return data;
}

export async function fetchStatsHistory(hours = 24): Promise<StatsHistoryItem[]> {
  const { data } = await api.get<StatsHistoryItem[]>('/stats/history', { params: { hours } });
  return data;
}

// --- PII Config ---

export async function fetchPiiConfig(): Promise<PiiSettings> {
  const { data } = await api.get<PiiSettings>('/config/pii');
  return data;
}

export async function updatePiiConfig(update: PiiSettingsUpdate): Promise<PiiSettings> {
  const { data } = await api.put<PiiSettings>('/config/pii', update);
  return data;
}

// --- Whitelist / Blacklist ---

export async function fetchWhitelist(): Promise<string[]> {
  const { data } = await api.get<{ whitelist: string[] }>('/config/whitelist');
  return data.whitelist;
}

export async function updateWhitelist(whitelist: string[]): Promise<string[]> {
  const { data } = await api.put<{ whitelist: string[] }>('/config/whitelist', { whitelist });
  return data.whitelist;
}

export async function fetchBlacklist(): Promise<string[]> {
  const { data } = await api.get<{ blacklist: string[] }>('/config/blacklist');
  return data.blacklist;
}

export async function updateBlacklist(blacklist: string[]): Promise<string[]> {
  const { data } = await api.put<{ blacklist: string[] }>('/config/blacklist', { blacklist });
  return data.blacklist;
}

// --- Custom Rules ---

export async function fetchRules(): Promise<CustomRule[]> {
  const { data } = await api.get<CustomRule[]>('/config/rules');
  return data;
}

export async function createRule(rule: Omit<CustomRule, 'id'>): Promise<CustomRule> {
  const { data } = await api.post<CustomRule>('/config/rules', rule);
  return data;
}

export async function updateRule(id: string, rule: Partial<CustomRule>): Promise<CustomRule> {
  const { data } = await api.put<CustomRule>(`/config/rules/${id}`, rule);
  return data;
}

export async function deleteRule(id: string): Promise<void> {
  await api.delete(`/config/rules/${id}`);
}

// --- Endpoints ---

export async function fetchEndpoints(): Promise<LlmEndpoint[]> {
  const { data } = await api.get<LlmEndpoint[]>('/config/endpoints');
  return data;
}

export async function createEndpoint(ep: Omit<LlmEndpoint, 'id'>): Promise<LlmEndpoint> {
  const { data } = await api.post<LlmEndpoint>('/config/endpoints', ep);
  return data;
}

export async function updateEndpoint(id: string, ep: Partial<LlmEndpoint>): Promise<LlmEndpoint> {
  const { data } = await api.put<LlmEndpoint>(`/config/endpoints/${id}`, ep);
  return data;
}

export async function deleteEndpoint(id: string): Promise<void> {
  await api.delete(`/config/endpoints/${id}`);
}

export async function testEndpoint(id: string): Promise<EndpointTestResult> {
  const { data } = await api.post<EndpointTestResult>(`/config/endpoints/${id}/test`);
  return data;
}

// --- Logs ---

export async function fetchLogs(page = 1, pageSize = 20): Promise<LogsResponse> {
  const { data } = await api.get<LogsResponse>('/logs', { params: { page, page_size: pageSize } });
  return data;
}

export async function fetchLogDetail(id: string): Promise<LogEntry> {
  const { data } = await api.get<LogEntry>(`/logs/${id}`);
  return data;
}

export function getLogsExportUrl(): string {
  return '/api/v1/logs/export';
}

// --- Playground ---

export async function playgroundAnonymize(text: string, language = 'ru'): Promise<AnonymizeResponse> {
  const { data } = await api.post<AnonymizeResponse>('/playground/anonymize', { text, language });
  return data;
}

export async function playgroundChat(
  text: string,
  language = 'ru',
  endpointId?: string,
  model?: string,
): Promise<PlaygroundChatResponse> {
  const { data } = await api.post<PlaygroundChatResponse>('/playground/chat', {
    text,
    language,
    endpoint_id: endpointId,
    model,
  });
  return data;
}
