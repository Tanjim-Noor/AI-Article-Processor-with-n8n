import { useState, useEffect } from 'react';
import { ArticleProcessorForm } from '@/components/ArticleProcessorForm';
import { checkHealth } from '@/lib/api';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Button } from '@/components/ui/button';
import { Wifi, WifiOff, Activity, Moon, Sun } from 'lucide-react';

function App() {
  const [isDarkMode, setIsDarkMode] = useState(() => {
    if (typeof window !== 'undefined') {
      return localStorage.getItem('theme') === 'dark' || 
             (!localStorage.getItem('theme') && window.matchMedia('(prefers-color-scheme: dark)').matches);
    }
    return false;
  });

  const [healthStatus, setHealthStatus] = useState<{
    isOnline: boolean;
    backendStatus: string;
    n8nStatus: string;
    lastCheck: Date | null;
  }>({ 
    isOnline: false, 
    backendStatus: 'checking', 
    n8nStatus: 'unknown', 
    lastCheck: null 
  });

  useEffect(() => {
    const root = window.document.documentElement;
    if (isDarkMode) {
      root.classList.add('dark');
      localStorage.setItem('theme', 'dark');
    } else {
      root.classList.remove('dark');
      localStorage.setItem('theme', 'light');
    }
  }, [isDarkMode]);

  const checkSystemHealth = async () => {
    try {
      const health = await checkHealth();
      setHealthStatus({
        isOnline: true,
        backendStatus: health.status,
        n8nStatus: health.n8n_connectivity,
        lastCheck: new Date(),
      });
    } catch (error) {
      console.error('Health check failed:', error);
      setHealthStatus(prev => ({
        ...prev,
        isOnline: false,
        backendStatus: 'offline',
        n8nStatus: 'unknown',
        lastCheck: new Date(),
      }));
    }
  };

  useEffect(() => {
    checkSystemHealth();
    const interval = setInterval(checkSystemHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-background text-foreground">
      <header className="sticky top-0 z-50 w-full border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="relative">
                <Activity className="h-8 w-8 text-primary" />
                <div className="absolute -top-1 -right-1 h-3 w-3 rounded-full bg-primary animate-pulse" />
              </div>
              <div>
                <h1 className="text-xl font-bold">
                  AI Article Processing
                </h1>
                <p className="text-xs text-muted-foreground">
                  Powered by n8n + FastAPI + AI
                </p>
              </div>
            </div>
            
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                {healthStatus.isOnline ? (
                  <>
                    <Wifi className="h-4 w-4 text-green-500" />
                    <span className="text-sm font-medium hidden sm:inline">
                      Online
                    </span>
                  </>
                ) : (
                  <>
                    <WifiOff className="h-4 w-4 text-destructive" />
                    <span className="text-sm font-medium hidden sm:inline">
                      Offline
                    </span>
                  </>
                )}
              </div>
              
              <Button 
                variant="outline" 
                size="icon"
                onClick={() => setIsDarkMode(!isDarkMode)}
                aria-label="Toggle theme"
              >
                {isDarkMode ? (
                  <Sun className="h-5 w-5" />
                ) : (
                  <Moon className="h-5 w-5" />
                )}
              </Button>
            </div>
          </div>
        </div>
      </header>

      <main className="container mx-auto px-4 py-8">
        {!healthStatus.isOnline && healthStatus.lastCheck && (
          <div className="max-w-3xl mx-auto mb-6">
            <Alert variant="destructive">
              <WifiOff className="h-4 w-4" />
              <AlertDescription>
                <strong className="font-semibold">Backend Connection Failed</strong>
                <p className="mt-1 text-sm">
                  Unable to connect to the backend server at localhost:8000. 
                  Please ensure the FastAPI server and n8n are running.
                </p>
                <span className="text-xs opacity-75 mt-2 block">
                  Last checked: {healthStatus.lastCheck.toLocaleTimeString()}
                </span>
              </AlertDescription>
            </Alert>
          </div>
        )}

        <ArticleProcessorForm />

        <div className="max-w-3xl mx-auto mt-8">
          <div className="bg-card border rounded-lg p-6 shadow-sm">
            <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
              <Activity className="h-5 w-5 text-primary" />
              System Status
            </h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="flex items-center justify-between p-3 bg-muted rounded-md">
                <span className="font-medium text-sm">Backend</span>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  healthStatus.backendStatus === 'healthy' 
                    ? 'bg-green-500/10 text-green-600 dark:text-green-400'
                    : 'bg-destructive/10 text-destructive'
                }`}>
                  {healthStatus.backendStatus}
                </span>
              </div>
              <div className="flex items-center justify-between p-3 bg-muted rounded-md">
                <span className="font-medium text-sm">n8n</span>
                <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                  healthStatus.n8nStatus === 'connected' 
                    ? 'bg-green-500/10 text-green-600 dark:text-green-400'
                    : 'bg-yellow-500/10 text-yellow-600 dark:text-yellow-400'
                }`}>
                  {healthStatus.n8nStatus}
                </span>
              </div>
            </div>
            {healthStatus.lastCheck && (
              <div className="mt-4 pt-4 border-t text-xs text-muted-foreground">
                Last updated: {healthStatus.lastCheck.toLocaleString()}
              </div>
            )}
          </div>
        </div>
      </main>

      <footer className="border-t bg-muted/40">
        <div className="container mx-auto px-4 py-6">
          <div className="text-center text-sm text-muted-foreground">
            <p>AI Article Processing System</p>
            <p className="text-xs mt-1">
              Data Flow: Frontend → Backend → n8n → AI → Google Sheets → Email
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}

export default App;
