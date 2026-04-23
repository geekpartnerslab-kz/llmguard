export interface PiiCategoryConfig {
  entity_type: string;
  enabled: boolean;
  strategy: string; // replace | faker | hash
  threshold: number;
}

export interface PiiSettings {
  categories: PiiCategoryConfig[];
  whitelist: string[];
  blacklist: string[];
}

export interface PiiSettingsUpdate {
  categories?: PiiCategoryConfig[];
  whitelist?: string[];
  blacklist?: string[];
}

export interface CustomRule {
  id?: string;
  name: string;
  entity_type: string;
  regex_pattern: string;
  context_words: string[];
  score: number;
  enabled: boolean;
}

export interface LlmEndpoint {
  id?: string;
  name: string;
  url: string;
  api_key: string;
  default_model: string;
  max_tokens: number;
  is_active: boolean;
}

export interface EndpointTestResult {
  success: boolean;
  message: string;
  latency_ms: number | null;
}

export interface StatsResponse {
  total_requests: number;
  total_entities_found: number;
  entities_by_type: Record<string, number>;
  requests_today: number;
  uptime_seconds: number;
}

export interface StatsHistoryItem {
  timestamp: string;
  requests: number;
  entities: number;
}

export interface EntityFound {
  entity_type?: string;
  start?: number;
  end?: number;
  score?: number;
  original_value?: string;
  replacement?: string;
  [key: string]: unknown;
}

export interface LogEntry {
  id: string;
  timestamp: string;
  original_text: string;
  anonymized_text: string;
  llm_response: string;
  deanonymized_response: string;
  entities_found: EntityFound[];
  endpoint_name: string;
  status: string;
}

export interface LogsResponse {
  items: LogEntry[];
  total: number;
  page: number;
  page_size: number;
}

export interface AnonymizeResponse {
  anonymized_text: string;
  session_id: string;
  entities_found: EntityFound[];
}

export interface PlaygroundChatResponse {
  anonymized_text: string;
  entities_found: EntityFound[];
  llm_response: string;
  deanonymized_response: string;
  session_id: string;
}
