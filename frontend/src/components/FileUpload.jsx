import { useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { Upload, FileText, X } from 'lucide-react'

export default function FileUpload({ file, onFileChange }) {
  const onDrop = useCallback((acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      onFileChange(acceptedFiles[0])
    }
  }, [onFileChange])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
    },
    maxFiles: 1,
    maxSize: 10 * 1024 * 1024,
  })

  if (file) {
    return (
      <div className="flex items-center gap-3 p-4 bg-primary-50 border border-primary-200 rounded-lg">
        <FileText className="w-8 h-8 text-primary-600" />
        <div className="flex-1 min-w-0">
          <p className="text-sm font-medium text-gray-900 truncate">{file.name}</p>
          <p className="text-xs text-gray-500">{(file.size / 1024).toFixed(1)} KB</p>
        </div>
        <button
          onClick={(e) => { e.stopPropagation(); onFileChange(null) }}
          className="p-1 hover:bg-primary-100 rounded"
        >
          <X className="w-4 h-4 text-gray-500" />
        </button>
      </div>
    )
  }

  return (
    <div
      {...getRootProps()}
      className={`border-2 border-dashed rounded-lg p-8 text-center cursor-pointer transition-colors ${
        isDragActive ? 'border-primary-400 bg-primary-50' : 'border-gray-300 hover:border-primary-300 hover:bg-gray-50'
      }`}
    >
      <input {...getInputProps()} />
      <Upload className="w-10 h-10 text-gray-400 mx-auto mb-3" />
      <p className="text-sm font-medium text-gray-700">
        {isDragActive ? 'Drop your resume here' : 'Drag & drop your resume, or click to browse'}
      </p>
      <p className="text-xs text-gray-500 mt-1">PDF or DOCX, max 10MB</p>
    </div>
  )
}
