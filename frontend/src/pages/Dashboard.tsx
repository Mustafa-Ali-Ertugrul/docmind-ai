import { Upload, FileText, Search, Brain, TrendingUp, Clock } from 'lucide-react'
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'

const stats = [
  { name: 'Total Documents', value: '1,234', icon: FileText, change: '+12%' },
  { name: 'Processed Today', value: '56', icon: Brain, change: '+8%' },
  { name: 'Search Queries', value: '2,341', icon: Search, change: '+23%' },
  { name: 'Avg. Processing', value: '2.3s', icon: Clock, change: '-5%' },
]

const recentActivity = [
  { id: 1, action: 'Document uploaded', file: 'Q4_Financial_Report.pdf', time: '2 min ago', status: 'completed' },
  { id: 2, action: 'Analysis complete', file: 'Research_Paper_v3.docx', time: '15 min ago', status: 'completed' },
  { id: 3, action: 'Processing started', file: 'Legal_Contract_2024.pdf', time: '1 hour ago', status: 'processing' },
  { id: 4, action: 'Document uploaded', file: 'Meeting_Notes_Dec.txt', time: '2 hours ago', status: 'completed' },
]

export function Dashboard() {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground">Welcome back! Here's an overview of your document intelligence.</p>
        </div>
        <Button>
          <Upload className="mr-2 h-4 w-4" />
          Upload Document
        </Button>
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
        {stats.map((stat) => {
          const Icon = stat.icon
          return (
            <Card key={stat.name}>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">{stat.name}</CardTitle>
                <Icon className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{stat.value}</div>
                <p className="text-xs text-green-600">{stat.change} from last month</p>
              </CardContent>
            </Card>
          )
        })}
      </div>

      <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">
        <Card className="col-span-4">
          <CardHeader>
            <CardTitle>Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {recentActivity.map((activity) => (
                <div key={activity.id} className="flex items-center justify-between p-3 bg-muted/50 rounded-lg">
                  <div className="flex items-center gap-3">
                    <div
                      className={`h-2 w-2 rounded-full ${
                        activity.status === 'completed' ? 'bg-green-500' : 'bg-yellow-500 animate-pulse'
                      }`}
                    />
                    <div>
                      <p className="font-medium">{activity.action}</p>
                      <p className="text-sm text-muted-foreground">{activity.file}</p>
                    </div>
                  </div>
                  <span className="text-sm text-muted-foreground">{activity.time}</span>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card className="col-span-3">
          <CardHeader>
            <CardTitle>Quick Actions</CardTitle>
          </CardHeader>
          <CardContent className="space-y-3">
            <Button variant="outline" className="w-full justify-start gap-3">
              <Upload className="h-4 w-4" />
              Upload New Document
            </Button>
            <Button variant="outline" className="w-full justify-start gap-3">
              <Search className="h-4 w-4" />
              Search Documents
            </Button>
            <Button variant="outline" className="w-full justify-start gap-3">
              <Brain className="h-4 w-4" />
              Run AI Analysis
            </Button>
            <Button variant="outline" className="w-full justify-start gap-3">
              <TrendingUp className="h-4 w-4" />
              View Analytics
            </Button>
          </CardContent>
        </Card>
      </div>
    </div>
  )
}