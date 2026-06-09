import { create } from 'zustand'
import { ChatMessage, ChatSession } from '../api/client'

interface ChatState {
  messages: ChatMessage[]
  sessions: ChatSession[]
  currentSessionId: string | null
  selectedDocuments: string[]
  isLoading: boolean

  addMessage: (message: ChatMessage) => void
  setMessages: (messages: ChatMessage[]) => void
  setSessions: (sessions: ChatSession[]) => void
  setCurrentSession: (sessionId: string | null) => void
  toggleDocument: (docId: string) => void
  setSelectedDocuments: (docIds: string[]) => void
  setLoading: (loading: boolean) => void
  clearMessages: () => void
}

export const useChatStore = create<ChatState>((set) => ({
  messages: [],
  sessions: [],
  currentSessionId: null,
  selectedDocuments: [],
  isLoading: false,

  addMessage: (message) => set((state) => ({
    messages: [...state.messages, message]
  })),

  setMessages: (messages) => set({ messages }),

  setSessions: (sessions) => set({ sessions }),

  setCurrentSession: (sessionId) => set({ currentSessionId: sessionId }),

  toggleDocument: (docId) => set((state) => ({
    selectedDocuments: state.selectedDocuments.includes(docId)
      ? state.selectedDocuments.filter(id => id !== docId)
      : [...state.selectedDocuments, docId]
  })),

  setSelectedDocuments: (docIds) => set({ selectedDocuments: docIds }),

  setLoading: (loading) => set({ isLoading: loading }),

  clearMessages: () => set({ messages: [], currentSessionId: null })
}))