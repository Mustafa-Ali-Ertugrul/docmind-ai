import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider, useQuery, useQueryClient } from '@tanstack/react-query'
import { Layout } from './components/Layout'
import { Dashboard } from './pages/Dashboard'
import { Settings } from './pages/Settings'
import ChatInterface from './components/ChatInterface'
import DocumentUploader from './components/DocumentUploader'
import DocumentList from './components/DocumentList'
import { documentApi } from './api/client'
import './index.css'

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 5,
      refetchOnWindowFocus: false,
    },
  },
})

function ChatPage() {
  const { data: documents } = useQuery({
    queryKey: ['documents'],
    queryFn: documentApi.list,
  })
  return <ChatInterface documents={documents?.items || []} />
}

function UploadPage() {
  const queryClient = useQueryClient()
  return (
    <div className="p-6">
      <DocumentUploader onUploadSuccess={() => queryClient.invalidateQueries({ queryKey: ['documents'] })} />
    </div>
  )
}

function DocumentsPage() {
  const { data: documents, refetch } = useQuery({
    queryKey: ['documents'],
    queryFn: documentApi.list,
  })
  return <DocumentList documents={documents?.items || []} onRefresh={refetch} />
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/documents" element={<DocumentsPage />} />
            <Route path="/upload" element={<UploadPage />} />
            <Route path="/settings" element={<Settings />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App