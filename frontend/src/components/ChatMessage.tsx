import React from 'react'
import { User, Bot, BookOpen } from 'lucide-react'
import { ChatMessage as ChatMessageType } from '../api/client'

interface ChatMessageProps {
  message: ChatMessageType
}

const ChatMessage: React.FC<ChatMessageProps> = ({ message }) => {
  const isUser = message.role === 'user'

  return (
    <div className={`flex gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser ? 'bg-primary-600' : 'bg-gray-200'
      }`}>
        {isUser ? (
          <User className="w-5 h-5 text-white" />
        ) : (
          <Bot className="w-5 h-5 text-gray-600" />
        )}
      </div>

      <div className={`max-w-[80%] ${isUser ? 'chat-message-user' : 'chat-message-assistant'}`}>
        <div className="whitespace-pre-wrap">{message.content}</div>

        {!isUser && message.sources && message.sources.length > 0 && (
          <div className="source-citation">
            <div className="flex items-center gap-1 mb-1">
              <BookOpen className="w-3 h-3" />
              <span className="font-medium">Kaynaklar:</span>
            </div>
            <div className="space-y-1">
              {message.sources.map((source, idx) => (
                <div key={idx} className="bg-gray-50 p-2 rounded">
                  <div className="font-medium text-gray-700">
                    {source.document_name} (Bölüm {source.chunk_index})
                  </div>
                  <div className="text-gray-600 mt-1">
                    {source.content_preview}
                  </div>
                  <div className="text-gray-400 mt-1">
                    Benzerlik: {(source.similarity_score * 100).toFixed(1)}%
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

export default ChatMessage
