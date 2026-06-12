import React from 'react'
import { Upload, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
import { useMutation } from '@tanstack/react-query'
import { documentApi } from '../api/client'

interface DocumentUploaderProps {
  onUploadSuccess: () => void
}

const DocumentUploader: React.FC<DocumentUploaderProps> = ({ onUploadSuccess }) => {
  const uploadMutation = useMutation({
    mutationFn: (file: File) => documentApi.upload(file),
    onSuccess: () => {
      onUploadSuccess()
    }
  })

  const [isDragActive, setIsDragActive] = React.useState(false)

  const uploadFiles = (files: FileList | null) => {
    if (!files) return

    Array.from(files).forEach((file) => {
      uploadMutation.mutate(file)
    })
  }

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Doküman Yükle</h2>
        <p className="text-sm text-gray-500 mt-1">
          PDF, DOCX veya TXT dosyalarını yükleyin. Maksimum 50MB.
        </p>
      </div>

      <label
        onDragEnter={() => setIsDragActive(true)}
        onDragLeave={() => setIsDragActive(false)}
        onDragOver={(event) => {
          event.preventDefault()
          setIsDragActive(true)
        }}
        onDrop={(event) => {
          event.preventDefault()
          setIsDragActive(false)
          uploadFiles(event.dataTransfer.files)
        }}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-gray-400'
        }`}
      >
        <input
          type="file"
          multiple
          accept=".pdf,.docx,.txt,application/pdf,application/vnd.openxmlformats-officedocument.wordprocessingml.document,text/plain"
          className="sr-only"
          onChange={(event) => uploadFiles(event.target.files)}
        />

        <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />

        <p className="text-lg font-medium text-gray-700">
          {isDragActive ? 'Dosyaları buraya bırakın...' : 'Dosyaları sürükleyin veya tıklayın'}
        </p>

        <p className="text-sm text-gray-500 mt-2">
          PDF, DOCX, TXT (max 50MB)
        </p>
      </label>

      {uploadMutation.isPending && (
        <div className="mt-4 p-4 bg-blue-50 rounded-lg flex items-center gap-3">
          <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />
          <span className="text-sm text-blue-700">Doküman yükleniyor...</span>
        </div>
      )}

      {uploadMutation.isSuccess && (
        <div className="mt-4 p-4 bg-green-50 rounded-lg flex items-center gap-3">
          <CheckCircle className="w-5 h-5 text-green-600" />
          <span className="text-sm text-green-700">Doküman başarıyla yüklendi! İşleme başladı...</span>
        </div>
      )}

      {uploadMutation.isError && (
        <div className="mt-4 p-4 bg-red-50 rounded-lg flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-red-600" />
          <span className="text-sm text-red-700">Yükleme başarısız oldu. Lütfen tekrar deneyin.</span>
        </div>
      )}
    </div>
  )
}

export default DocumentUploader
