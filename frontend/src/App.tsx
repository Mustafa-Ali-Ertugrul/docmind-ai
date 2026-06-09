import React from 'react'
import { useQuery } from '@tanstack/react-query'
import { documentApi } from './api/client'
import ChatInterface from './components/ChatInterface'
import DocumentUploader from './components/DocumentUploader'
import DocumentList from './components/DocumentList'
import Sidebar from './components/Sidebar'
import { FileText } from 'lucide-react'

type Tab = 'chat' | 'documents' | 'upload'

function App() {
  const [activeTab, setActiveTab] = React.useState<Tab>('chat')

  const { data: documents, refetch } = useQuery({
    queryKey: ['documents'],
    queryFn: documentApi.list
  })

  return (
    <div className="flex h-screen bg-gray-100">
      <Sidebar activeTab={activeTab} onTabChange={setActiveTab} />

      <div className="flex-1 flex flex-col overflow-hidden">
        <header className="bg-white border-b border-gray-200 px-6 py-4">
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <FileText className="w-8 h-8 text-primary-600" />
            DocMind AI
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            Yapay Zeka Destekli Dokuman Analizi
          </p>
        </header>

        <main className="flex-1 overflow-hidden">
          {activeTab === 'chat' && (
            <ChatInterface documents={documents?.items || []} />
          )}
          {activeTab === 'documents' && (
            <DocumentList
              documents={documents?.items || []}
              onRefresh={refetch}
            />
          )}
          {activeTab === 'upload' && (
            <DocumentUploader onUploadSuccess={refetch} />
          )}
        </main>
      </div>
    </div>
  )
}

export default App