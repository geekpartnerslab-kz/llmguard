import { create } from 'zustand';
import type { PiiSettings, CustomRule, LlmEndpoint, StatsResponse } from '../types';
import * as api from '../api/client';

interface ConfigState {
  // PII settings
  piiSettings: PiiSettings | null;
  piiLoading: boolean;
  loadPiiSettings: () => Promise<void>;
  savePiiSettings: (update: Partial<PiiSettings>) => Promise<void>;

  // Custom rules
  rules: CustomRule[];
  rulesLoading: boolean;
  loadRules: () => Promise<void>;
  addRule: (rule: Omit<CustomRule, 'id'>) => Promise<void>;
  editRule: (id: string, rule: Partial<CustomRule>) => Promise<void>;
  removeRule: (id: string) => Promise<void>;

  // Endpoints
  endpoints: LlmEndpoint[];
  endpointsLoading: boolean;
  loadEndpoints: () => Promise<void>;
  addEndpoint: (ep: Omit<LlmEndpoint, 'id'>) => Promise<void>;
  editEndpoint: (id: string, ep: Partial<LlmEndpoint>) => Promise<void>;
  removeEndpoint: (id: string) => Promise<void>;

  // Stats
  stats: StatsResponse | null;
  statsLoading: boolean;
  loadStats: () => Promise<void>;
}

export const useConfigStore = create<ConfigState>((set, get) => ({
  // PII settings
  piiSettings: null,
  piiLoading: false,
  loadPiiSettings: async () => {
    set({ piiLoading: true });
    try {
      const data = await api.fetchPiiConfig();
      set({ piiSettings: data });
    } finally {
      set({ piiLoading: false });
    }
  },
  savePiiSettings: async (update) => {
    set({ piiLoading: true });
    try {
      const data = await api.updatePiiConfig(update);
      set({ piiSettings: data });
    } finally {
      set({ piiLoading: false });
    }
  },

  // Custom rules
  rules: [],
  rulesLoading: false,
  loadRules: async () => {
    set({ rulesLoading: true });
    try {
      const data = await api.fetchRules();
      set({ rules: data });
    } finally {
      set({ rulesLoading: false });
    }
  },
  addRule: async (rule) => {
    await api.createRule(rule);
    await get().loadRules();
  },
  editRule: async (id, rule) => {
    await api.updateRule(id, rule);
    await get().loadRules();
  },
  removeRule: async (id) => {
    await api.deleteRule(id);
    await get().loadRules();
  },

  // Endpoints
  endpoints: [],
  endpointsLoading: false,
  loadEndpoints: async () => {
    set({ endpointsLoading: true });
    try {
      const data = await api.fetchEndpoints();
      set({ endpoints: data });
    } finally {
      set({ endpointsLoading: false });
    }
  },
  addEndpoint: async (ep) => {
    await api.createEndpoint(ep);
    await get().loadEndpoints();
  },
  editEndpoint: async (id, ep) => {
    await api.updateEndpoint(id, ep);
    await get().loadEndpoints();
  },
  removeEndpoint: async (id) => {
    await api.deleteEndpoint(id);
    await get().loadEndpoints();
  },

  // Stats
  stats: null,
  statsLoading: false,
  loadStats: async () => {
    set({ statsLoading: true });
    try {
      const data = await api.fetchStats();
      set({ stats: data });
    } finally {
      set({ statsLoading: false });
    }
  },
}));
