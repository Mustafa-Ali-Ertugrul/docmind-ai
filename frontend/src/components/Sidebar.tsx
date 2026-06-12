import React from 'react'
import { MessageSquare, FileText, Upload, Settings } from 'lucide-react'

type Tab = 'chat' | 'documents' | 'upload'

interface SidebarProps {
  activeTab: Tab
  onTabChange: (tab: Tab) => void
}

const Sidebar: React.FC<SidebarProps> = ({ activeTab, onTabChange }) => {
  const tabs = [
    { id: 'chat' as Tab, label: 'Sohbet', icon: MessageSquare },
    { id: 'documents' as Tab, label: 'Dokümanlar', icon: FileText },
    { id: 'upload' as Tab, label: 'Yükle', icon: Upload },
  ]

  return (
    <div className="w-64 bg-white border-r border-gray-200 flex flex-col">
      <div className="p-4">
        <div className="flex items-center gap-2 mb-6">
          <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
            <FileText className="w-5 h-5 text-white" />
          </div>
          <span className="font-bold text-lg">DocMind</span>
        </div>

        <nav className="space-y-1">
          {tabs.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                onClick={() => onTabChange(tab.id)}
                className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                  activeTab === tab.id
                    ? 'bg-primary-50 text-primary-700'
                    : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                <Icon className="w-5 h-5" />
                {tab.label}
              </button>
            )
          })}
        </nav>
      </div>

      <div className="mt-auto p-4 border-t border-gray-200">
        <div className="flex items-center gap-2 text-sm text-gray-500">
          <Settings className="w-4 h-4" />
          <span>Ayarlar</span>
        </div>
      </div>
    </div>
  )
}

export default Sidebar
