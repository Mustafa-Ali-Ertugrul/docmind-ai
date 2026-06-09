import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface Document {
  id: string
  filename: string
  original_name: string
  file_size: number
  mime_type: string
  status: 'processing' | 'ready' | 'error'
  created_at: string
  chunk_count?: number
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: SourceCitation[]
  created_at: string
}

export interface SourceCitation {
  document_id: string
  document_name: string
  chunk_index: number
  content_preview: string
  similarity_score: number
}

export interface ChatSession {
  id: string
  title: string | null
  document_ids: string[]
  created_at: string
  updated_at: string
  message_count: number
}

export const documentApi = {
  upload: async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    const response = await apiClient.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    return response.data
  },

  list: async (): Promise<{ items: Document[]; total: number }> => {
    const response = await apiClient.get('/documents')
    return response.data
  },

  delete: async (id: string) => {
    await apiClient.delete(`/documents/${id}`)
  }
}

export const chatApi = {
  sendMessage: async (message: string, sessionId?: string, documentIds?: string[]) => {
    const response = await apiClient.post('/chat', {
      message,
      session_id: sessionId,
      document_ids: documentIds,
    })
    return response.data
  },

  listSessions: async (): Promise<ChatSession[]> => {
    const response = await apiClient.get('/chat/sessions')
    return response.data
  },

  getMessages: async (sessionId: string): Promise<ChatMessage[]> => {
    const response = await apiClient.get(`/chat/sessions/${sessionId}/messages`)
    return response.data
  }
}