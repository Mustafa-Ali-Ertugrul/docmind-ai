import { Search, Filter, MoreVertical, FileText, Download, Trash2 } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { useState } from 'react'

const documents = [
  { id: 1, name: 'Q4_Financial_Report.pdf', type: 'PDF', size: '2.4 MB', uploaded: '2024-01-15', status: 'processed' },
  { id: 2, name: 'Research_Paper_v3.docx', type: 'DOCX', size: '1.8 MB', uploaded: '2024-01-14', status: 'processed' },
  { id: 3, name: 'Legal_Contract_2024.pdf', type: 'PDF', size: '3.2 MB', uploaded: '2024-01-13', status: 'processing' },
  { id: 4, name: 'Meeting_Notes_Dec.txt', type: 'TXT', size: '45 KB', uploaded: '2024-01-12', status: 'processed' },
  { id: 5, name: 'Project_Proposal.pdf', type: 'PDF', size: '5.1 MB', uploaded: '2024-01-11', status: 'processed' },
]

export function Documents() {
  const [searchQuery, setSearchQuery] = useState('')

  const filteredDocs = documents.filter(doc => 
    doc.name.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Documents</h1>
          <p className="text-muted-foreground">Manage and organize your uploaded documents.</p>
        </div>
        <Button>
          Upload New
        </Button>
      </div>

      <Card>
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle>All Documents</CardTitle>
            <div className="flex items-center gap-2">
              <div className="relative">
                <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
                <input
                  type="text"
                  placeholder="Search documents..."
                  className="h-9 w-[250px] rounded-md border border-input bg-background pl-8 text-sm shadow-sm transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                />
              </div>
              <Button variant="outline" size="icon">
                <Filter className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          <div className="relative w-full overflow-auto">
            <table className="w-full caption-bottom text-sm">
              <thead className="[&_tr]:border-b">
                <tr className="border-b transition-colors hover:bg-muted/50 data-[state=selected]:bg-muted">
                  <th className="h-10 px-2 text-left align-middle font-medium text-muted-foreground">Name</th>
                  <th className="h-10 px-2 text-left align-middle font-medium text-muted-foreground">Type</th>
                  <th className="h-10 px-2 text-left align-middle font-medium text-muted-foreground">Size</th>
                  <th className="h-10 px-2 text-left align-middle font-medium text-muted-foreground">Uploaded</th>
                  <th className="h-10 px-2 text-left align-middle font-medium text-muted-foreground">Status</th>
                  <th className="h-10 px-2 text-right align-middle font-medium text-muted-foreground">Actions</th>
                </tr>
              </thead>
              <tbody className="[&_tr:last-child]:border-0">
                {filteredDocs.map((doc) => (
                  <tr key={doc.id} className="border-b transition-colors hover:bg-muted/50">
                    <td className="p-2 align-middle">
                      <div className="flex items-center gap-2">
                        <FileText className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">{doc.name}</span>
                      </div>
                    </td>
                    <td className="p-2 align-middle">
                      <span className="inline-flex items-center rounded-full border px-2 py-0.5 text-xs font-medium">
                        {doc.type}
                      </span>
                    </td>
                    <td className="p-2 align-middle text-muted-foreground">{doc.size}</td>
                    <td className="p-2 align-middle text-muted-foreground">{doc.uploaded}</td>
                    <td className="p-2 align-middle">
                      <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs font-medium ${
                        doc.status === 'processed' 
                          ? 'bg-green-100 text-green-700' 
                          : 'bg-yellow-100 text-yellow-700'
                      }`}>
                        {doc.status}
                      </span>
                    </td>
                    <td className="p-2 align-middle text-right">
                      <div className="flex items-center justify-end gap-1">
                        <Button variant="ghost" size="icon">
                          <Download className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon">
                          <Trash2 className="h-4 w-4" />
                        </Button>
                        <Button variant="ghost" size="icon">
                          <MoreVertical className="h-4 w-4" />
                        </Button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}