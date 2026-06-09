import React, { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, File, CheckCircle, AlertCircle, Loader2 } from 'lucide-react'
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

  const onDrop = useCallback((acceptedFiles: File[]) => {
    acceptedFiles.forEach((file) => {
      uploadMutation.mutate(file)
    })
  }, [])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt']
    },
    maxSize: 50 * 1024 * 1024
  })

  return (
    <div className="p-6 max-w-2xl mx-auto">
      <div className="mb-6">
        <h2 className="text-xl font-semibold text-gray-900">Dokuman Yukle</h2>
        <p className="text-sm text-gray-500 mt-1">
          PDF, DOCX veya TXT dosyalarini yukleyin. Maksimum 50MB.
        </p>
      </div>

      <div
        {...getRootProps()}
        className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
          isDragActive
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-gray-400'
        }`}
      >
        <input {...getInputProps()} />

        <Upload className="w-12 h-12 text-gray-400 mx-auto mb-4" />

        <p className="text-lg font-medium text-gray-700">
          {isDragActive ? 'Dosyalari buraya birakin...' : 'Dosyalari surukleyin veya tiklayin'}
        </p>

        <p className="text-sm text-gray-500 mt-2">
          PDF, DOCX, TXT (max 50MB)
        </p>
      </div>

      {uploadMutation.isPending && (
        <div className="mt-4 p-4 bg-blue-50 rounded-lg flex items-center gap-3">
          <Loader2 className="w-5 h-5 text-blue-600 animate-spin" />
          <span className="text-sm text-blue-700">Dokuman yukleniyor...</span>
        </div>
      )}

      {uploadMutation.isSuccess && (
        <div className="mt-4 p-4 bg-green-50 rounded-lg flex items-center gap-3">
          <CheckCircle className="w-5 h-5 text-green-600" />
          <span className="text-sm text-green-700">Dokuman basariyla yuklendi! Isleme basladi...</span>
        </div>
      )}

      {uploadMutation.isError && (
        <div className="mt-4 p-4 bg-red-50 rounded-lg flex items-center gap-3">
          <AlertCircle className="w-5 h-5 text-red-600" />
          <span className="text-sm text-red-700">Yukleme basarisiz oldu. Lutfen tekrar deneyin.</span>
        </div>
      )}
    </div>
  )
}

export default DocumentUploader