import React from 'react'
import { useMutation } from '@tanstack/react-query'
import { Send, FileText, Loader2 } from 'lucide-react'
import { chatApi, Document } from '../api/client'
import ChatMessage from './ChatMessage'
import { useChatStore } from '../stores/chatStore'

interface ChatInterfaceProps {
  documents: Document[]
}

const ChatInterface: React.FC<ChatInterfaceProps> = ({ documents }) => {
  const [input, setInput] = React.useState('')
  const [selectedDocumentIds, setSelectedDocumentIds] = React.useState<string[]>([])
  const { messages, addMessage, currentSessionId, setCurrentSession } = useChatStore()

  const sendMutation = useMutation({
    mutationFn: (message: string) =>
      chatApi.sendMessage(message, currentSessionId || undefined, selectedDocumentIds),
    onSuccess: (response) => {
      if (response.session_id) {
        setCurrentSession(response.session_id)
      }

      addMessage({
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: response.message,
        sources: response.sources,
        created_at: new Date().toISOString(),
      })
    },
  })

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault()

    const message = input.trim()
    if (!message || sendMutation.isPending) return

    addMessage({
      id: `user-${Date.now()}`,
      role: 'user',
      content: message,
      created_at: new Date().toISOString(),
    })

    setInput('')
    sendMutation.mutate(message)
  }

  const toggleDocument = (documentId: string) => {
    setSelectedDocumentIds((current) =>
      current.includes(documentId)
        ? current.filter((id) => id !== documentId)
        : [...current, documentId]
    )
  }

  return (
    <div className="grid h-full grid-cols-[minmax(0,1fr)_320px]">
      <section className="flex min-h-0 flex-col">
        <div className="flex-1 overflow-y-auto p-6">
          {messages.length === 0 ? (
            <div className="flex h-full items-center justify-center text-center">
              <div>
                <FileText className="mx-auto mb-4 h-12 w-12 text-gray-300" />
                <h2 className="text-xl font-semibold text-gray-900">Dokümanlarınızla sohbet edin</h2>
                <p className="mt-2 text-sm text-gray-500">
                  Bir doküman seçin ve içeriği hakkında soru sorun.
                </p>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              {messages.map((message) => (
                <ChatMessage key={message.id} message={message} />
              ))}
              {sendMutation.isPending && (
                <div className="flex items-center gap-2 text-sm text-gray-500">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Yanıt hazırlanıyor...
                </div>
              )}
            </div>
          )}
        </div>

        <form onSubmit={handleSubmit} className="border-t border-gray-200 bg-white p-4">
          <div className="flex gap-3">
            <input
              value={input}
              onChange={(event) => setInput(event.target.value)}
              placeholder="Dokümanlarınız hakkında soru sorun..."
              className="flex-1 rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-primary-500 focus:ring-2 focus:ring-primary-100"
            />
            <button
              type="submit"
              disabled={!input.trim() || sendMutation.isPending}
              className="inline-flex items-center gap-2 rounded-lg bg-primary-600 px-4 py-3 text-sm font-medium text-white transition-colors hover:bg-primary-700 disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Send className="h-4 w-4" />
              Gönder
            </button>
          </div>
        </form>
      </section>

      <aside className="border-l border-gray-200 bg-white p-4">
        <h3 className="font-semibold text-gray-900">Kaynak Dokümanlar</h3>
        <p className="mt-1 text-sm text-gray-500">Sohbette kullanılacak dokümanları seçin.</p>

        <div className="mt-4 space-y-2">
          {documents.length === 0 ? (
            <p className="rounded-lg bg-gray-50 p-3 text-sm text-gray-500">
              Henüz doküman yüklenmemiş.
            </p>
          ) : (
            documents.map((document) => (
              <label
                key={document.id}
                className="flex cursor-pointer items-start gap-3 rounded-lg border border-gray-200 p-3 hover:bg-gray-50"
              >
                <input
                  type="checkbox"
                  checked={selectedDocumentIds.includes(document.id)}
                  onChange={() => toggleDocument(document.id)}
                  className="mt-1"
                />
                <span>
                  <span className="block text-sm font-medium text-gray-900">{document.original_name}</span>
                  <span className="text-xs text-gray-500">{document.chunk_count || 0} parça</span>
                </span>
              </label>
            ))
          )}
        </div>
      </aside>
    </div>
  )
}

export default ChatInterface
