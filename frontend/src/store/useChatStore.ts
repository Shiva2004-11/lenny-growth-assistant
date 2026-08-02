import { create } from 'zustand';

export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  artifacts?: { markdown?: string; html?: string };
  sources?: Array<{
    document: string;
    page: string;
    episode?: string;
    chunk: string;
    quote: string;
  }>;
  feedback?: 'like' | 'dislike';
}

export type ArtifactType = 'html' | 'markdown' | 'code' | 'css';

export interface ArtifactData {
  messageId: string;
  title: string;
  type: ArtifactType;
  content: string;
}

export interface Session {
  id: string;
  title: string;
  created_at: string;
  is_pinned?: boolean;
}

interface ChatState {
  sessions: Session[];
  currentSessionId: string | null;
  messages: Message[];
  activeArtifact: ArtifactData | null;
  artifactOpen: boolean;
  isGenerating: boolean;
  uploadedDocument: { filename: string; indexed: boolean; chunks: number } | null;
  setSessions: (sessions: Session[]) => void;
  setCurrentSessionId: (id: string | null) => void;
  setMessages: (messages: Message[]) => void;
  addMessage: (message: Message) => void;
  updateLastMessage: (content: string) => void;
  setIsGenerating: (isGenerating: boolean) => void;
  toggleFeedback: (messageId: string, feedback: 'like' | 'dislike') => void;
  setUploadedDocument: (doc: { filename: string; indexed: boolean; chunks: number } | null) => void;
  updateSessionTitle: (id: string, title: string) => void;
  toggleSessionPin: (id: string, is_pinned: boolean) => void;
  deleteSession: (id: string) => void;
  openArtifact: (artifact: ArtifactData) => void;
  closeArtifact: () => void;
  theme: 'dark' | 'light' | 'system';
  setTheme: (theme: 'dark' | 'light' | 'system') => void;
}

export const useChatStore = create<ChatState>((set) => ({
  sessions: [],
  currentSessionId: null,
  messages: [],
  activeArtifact: null,
  artifactOpen: false,
  isGenerating: false,
  uploadedDocument: null,
  theme: (localStorage.getItem('theme') as any) || 'dark',
  setTheme: (theme) => {
    localStorage.setItem('theme', theme);
    set({ theme });
  },
  setSessions: (sessions) => set({ sessions }),
  setCurrentSessionId: (id) => set({ currentSessionId: id, messages: [], activeArtifact: null, artifactOpen: false }),
  setMessages: (messages) => set({ messages }),
  addMessage: (message) => set((state) => ({ messages: [...state.messages, message] })),
  updateLastMessage: (content) => set((state) => {
    if (!state.messages || state.messages.length === 0) return state;
    
    const newMessages = [...state.messages];
    const lastIndex = newMessages.length - 1;
    const lastMessage = newMessages[lastIndex];
    
    if (lastMessage && lastMessage.role === 'assistant') {
      newMessages[lastIndex] = {
        ...lastMessage,
        content: (lastMessage.content || '') + content
      };
      return { messages: newMessages };
    }
    return state;
  }),
  setIsGenerating: (isGenerating) => set({ isGenerating }),
  toggleFeedback: (messageId, feedback) => set((state) => ({
    messages: state.messages.map(msg => {
      if (msg.id === messageId) {
        return {
          ...msg,
          feedback: msg.feedback === feedback ? undefined : feedback
        };
      }
      return msg;
    })
  })),
  setUploadedDocument: (doc) => set({ uploadedDocument: doc }),
  updateSessionTitle: (id, title) => set((state) => ({
    sessions: state.sessions.map(s => s.id === id ? { ...s, title } : s)
  })),
  toggleSessionPin: (id, is_pinned) => set((state) => ({
    sessions: state.sessions.map(s => s.id === id ? { ...s, is_pinned } : s)
  })),
  deleteSession: (id) => set((state) => {
    const isCurrent = state.currentSessionId === id;
    return {
      sessions: state.sessions.filter(s => s.id !== id),
      currentSessionId: isCurrent ? null : state.currentSessionId,
      messages: isCurrent ? [] : state.messages,
      activeArtifact: isCurrent ? null : state.activeArtifact,
      artifactOpen: isCurrent ? false : state.artifactOpen
    };
  }),
  openArtifact: (artifact) => set({ activeArtifact: artifact, artifactOpen: true }),
  closeArtifact: () => set({ artifactOpen: false }),
}));
