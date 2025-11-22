import { create } from 'zustand';

export const useAuthStore = create((set) => ({
  user: null,
  token: localStorage.getItem('access_token') || null,
  isLoggedIn: !!localStorage.getItem('access_token'),

  setUser: (user) => set({ user }),
  setToken: (token) => {
    if (token) {
      localStorage.setItem('access_token', token);
    } else {
      localStorage.removeItem('access_token');
    }
    set({ token, isLoggedIn: !!token });
  },
  logout: () => {
    localStorage.removeItem('access_token');
    set({ user: null, token: null, isLoggedIn: false });
  },
}));

export const useChatStore = create((set) => ({
  messages: [],
  sessionId: null,
  isLoading: false,
  selectedModel: localStorage.getItem('selected_model') || 'gpt-3.5-turbo',
  availableModels: [],
  tokenInfo: null,
  musicAgentEnabled: false,
  testAgentEnabled: false,

  setMessages: (messages) => set({ messages }),
  addMessage: (message) => set((state) => ({
    messages: [...state.messages, message],
  })),
  setSessionId: (sessionId) => set({ sessionId }),
  setIsLoading: (isLoading) => set({ isLoading }),
  clearMessages: () => set({ messages: [], sessionId: null }),
  setSelectedModel: (model) => {
    localStorage.setItem('selected_model', model);
    set({ selectedModel: model });
  },
  setAvailableModels: (models) => set({ availableModels: models }),
  setTokenInfo: (tokenInfo) => set({ tokenInfo }),
  setMusicAgentEnabled: (enabled) => {
    localStorage.setItem('music_agent_enabled', enabled);
    set({ musicAgentEnabled: enabled });
  },
  setTestAgentEnabled: (enabled) => {
    localStorage.setItem('test_agent_enabled', enabled);
    set({ testAgentEnabled: enabled });
  },
}));

export const useSettingsStore = create((set) => ({
  apiConfig: null,
  profile: null,

  setApiConfig: (apiConfig) => set({ apiConfig }),
  setProfile: (profile) => set({ profile }),
}));
