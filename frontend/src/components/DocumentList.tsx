import React from 'react'
import { useMutation } from '@tanstack/react-query'
import { FileText, Trash2, Loader2, CheckCircle, AlertCircle, Clock } from 'lucide-react'
import { documentApi, Document } from '../api/client'

interface DocumentListProps {
  documents: Document[]
  onRefresh: () => void
}

const DocumentList: React.FC<DocumentListProps> = ({ documents, onRefresh }) => {
  const deleteMutation = useMutation({
    mutationFn: (id: string) => documentApi.delete(id),
    onSuccess: () => {
      onRefresh()
    }
  })

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'ready':
        return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'processing':
        return <Loader2 className="w-5 h-5 text-blue-500 animate-spin" />
      case 'error':
        return <AlertCircle className="w-5 h-5 text-red-500" />
      default:
        return <Clock className="w-5 h-5 text-gray-500" />
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'ready': return 'Hazır'
      case 'processing': return 'İşleniyor'
      case 'error': return 'Hata'
      default: return 'Beklemede'
    }
  }

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  return (
    <div className="p-6">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Dokümanlar</h2>
        <p className="text-sm text-gray-500 mt-1">
          Yüklenmiş dokümanlarınızı yönetin.
        </p>
      </div>

      {documents.length === 0 ? (
        <div className="text-center py-12">
          <FileText className="w-12 h-12 text-gray-300 mx-auto mb-4" />
          <p className="text-gray-500">Henüz doküman yüklenmemiş.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {documents.map((doc) => (
            <div
              key={doc.id}
              className="bg-white border border-gray-200 rounded-lg p-4 flex items-center justify-between hover:shadow-md transition-shadow"
            >
              <div className="flex items-center gap-4">
                <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                  <FileText className="w-5 h-5 text-primary-600" />
                </div>

                <div>
                  <h3 className="font-medium text-gray-900">{doc.original_name}</h3>
                  <div className="flex items-center gap-3 text-sm text-gray-500 mt-1">
                    <span>{formatFileSize(doc.file_size)}</span>
                    <span>•</span>
                    <span>{doc.chunk_count || 0} parça</span>
                    <span>•</span>
                    <span className="flex items-center gap-1">
                      {getStatusIcon(doc.status)}
                      {getStatusText(doc.status)}
                    </span>
                  </div>
                </div>
              </div>

              <button
                onClick={() => deleteMutation.mutate(doc.id)}
                disabled={deleteMutation.isPending}
                className="p-2 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-lg transition-colors"
              >
                <Trash2 className="w-5 h-5" />
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default DocumentList
