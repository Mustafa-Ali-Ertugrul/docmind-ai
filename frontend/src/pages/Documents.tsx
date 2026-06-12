import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { FileText, Trash2, CheckCircle, AlertCircle, Loader2, Clock } from 'lucide-react'
import { documentApi, Document } from '@/api/client'
import { Card, CardContent } from '@/components/ui/card'
import { Button } from '@/components/ui/button'

function formatFileSize(bytes: number) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
}

function getStatusIcon(status: string) {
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

function getStatusText(status: string) {
  switch (status) {
    case 'ready': return 'Hazır'
    case 'processing': return 'İşleniyor'
    case 'error': return 'Hata'
    default: return 'Beklemede'
  }
}

export function Documents() {
  const queryClient = useQueryClient()

  const { data, isLoading } = useQuery({
    queryKey: ['documents'],
    queryFn: documentApi.list,
  })

  const deleteMutation = useMutation({
    mutationFn: (id: string) => documentApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] })
    }
  })

  const documents = data?.items || []

  return (
    <div className="space-y-6 p-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Dokümanlar</h1>
        <p className="text-gray-500 mt-1">Yüklenmiş dokümanlarınızı yönetin.</p>
      </div>

      {isLoading ? (
        <div className="text-center py-12">
          <Loader2 className="w-8 h-8 text-primary-600 animate-spin mx-auto" />
          <p className="text-gray-500 mt-2">Dokümanlar yükleniyor...</p>
        </div>
      ) : documents.length === 0 ? (
        <Card>
          <CardContent className="text-center py-12">
            <FileText className="w-12 h-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500">Henüz doküman yüklenmemiş.</p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-3">
          {documents.map((doc: Document) => (
            <Card key={doc.id}>
              <CardContent className="p-4 flex items-center justify-between">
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
                <Button
                  variant="ghost"
                  size="icon"
                  onClick={() => deleteMutation.mutate(doc.id)}
                  disabled={deleteMutation.isPending}
                  className="text-gray-400 hover:text-red-600 hover:bg-red-50"
                >
                  <Trash2 className="w-5 h-5" />
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  )
}