import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useState } from 'react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { processArticle, getErrorMessage } from '@/lib/api';
import { Loader2, CheckCircle, AlertCircle } from 'lucide-react';

// Zod schema for form validation
const articleProcessSchema = z.object({
  email: z
    .string()
    .min(1, 'Email is required')
    .email('Please enter a valid email address'),
  article_url: z
    .string()
    .min(1, 'Article URL is required')
    .url('Please enter a valid URL'),
});

type ArticleProcessFormData = z.infer<typeof articleProcessSchema>;

interface ProcessingState {
  isLoading: boolean;
  success: boolean;
  error: string | null;
  sessionId: string | null;
  executionTime: number | null;
}

export function ArticleProcessorForm() {
  const [processingState, setProcessingState] = useState<ProcessingState>({
    isLoading: false,
    success: false,
    error: null,
    sessionId: null,
    executionTime: null,
  });

  const {
    register,
    handleSubmit,
    formState: { errors, isValid },
    reset,
  } = useForm<ArticleProcessFormData>({
    resolver: zodResolver(articleProcessSchema),
    mode: 'onChange',
    defaultValues: {
      email: '',
      article_url: '',
    },
  });

  const onSubmit = async (data: ArticleProcessFormData) => {
    setProcessingState({
      isLoading: true,
      success: false,
      error: null,
      sessionId: null,
      executionTime: null,
    });

    try {
      console.log('Submitting form data:', data);
      const response = await processArticle(data);
      
      setProcessingState({
        isLoading: false,
        success: true,
        error: null,
        sessionId: response.session_id,
        executionTime: response.result.execution_time,
      });

      reset();
    } catch (error) {
      console.error('Processing error:', error);
      setProcessingState({
        isLoading: false,
        success: false,
        error: getErrorMessage(error),
        sessionId: null,
        executionTime: null,
      });
    }
  };

  const handleReset = () => {
    reset();
    setProcessingState({
      isLoading: false,
      success: false,
      error: null,
      sessionId: null,
      executionTime: null,
    });
  };

  return (
    <div className="max-w-3xl mx-auto px-4">
      <Card className="shadow-lg border-2">
        <CardHeader className="text-center space-y-2 pb-8">
          <div className="mx-auto w-fit px-4 py-1.5 rounded-full bg-primary/10 text-primary text-xs font-medium mb-2">
            Powered by AI
          </div>
          <CardTitle className="text-3xl font-bold">
            AI Article Processor
          </CardTitle>
          <CardDescription className="text-base">
            Enter your email and article URL to get AI-powered summary and insights
          </CardDescription>
        </CardHeader>
        
        <CardContent className="space-y-6">
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            <div className="space-y-2">
              <label 
                htmlFor="email" 
                className="text-sm font-semibold"
              >
                Email Address
              </label>
              <Input
                id="email"
                type="email"
                placeholder="your.email@example.com"
                disabled={processingState.isLoading}
                {...register('email')}
                className={`h-11 ${errors.email ? 'border-destructive focus-visible:ring-destructive' : ''}`}
              />
              {errors.email && (
                <p className="text-sm text-destructive font-medium flex items-center gap-1">
                  <AlertCircle className="h-3.5 w-3.5" />
                  {errors.email.message}
                </p>
              )}
            </div>

            <div className="space-y-2">
              <label 
                htmlFor="article_url" 
                className="text-sm font-semibold"
              >
                Article URL
              </label>
              <Input
                id="article_url"
                type="url"
                placeholder="https://medium.com/@author/article-title"
                disabled={processingState.isLoading}
                {...register('article_url')}
                className={`h-11 ${errors.article_url ? 'border-destructive focus-visible:ring-destructive' : ''}`}
              />
              {errors.article_url && (
                <p className="text-sm text-destructive font-medium flex items-center gap-1">
                  <AlertCircle className="h-3.5 w-3.5" />
                  {errors.article_url.message}
                </p>
              )}
            </div>

            <div className="flex gap-3 pt-2">
              <Button 
                type="submit" 
                disabled={processingState.isLoading || !isValid}
                className="flex-1 h-11 font-semibold"
                size="lg"
              >
                {processingState.isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                    Processing...
                  </>
                ) : (
                  'Process Article'
                )}
              </Button>
              
              <Button 
                type="button" 
                variant="outline"
                onClick={handleReset}
                disabled={processingState.isLoading}
                className="h-11"
                size="lg"
              >
                Reset
              </Button>
            </div>
          </form>

          {processingState.isLoading && (
            <Alert className="border-primary/50 bg-primary/5">
              <Loader2 className="h-4 w-4 animate-spin text-primary" />
              <AlertDescription>
                <strong className="text-foreground">Processing your article...</strong>
                <p className="text-sm text-muted-foreground mt-1">
                  This may take 60+ seconds. Our AI is analyzing the content, generating insights, 
                  saving to Google Sheets, and preparing your email.
                </p>
              </AlertDescription>
            </Alert>
          )}

          {processingState.success && processingState.sessionId && (
            <Alert className="border-green-500/50 bg-green-500/10">
              <CheckCircle className="h-4 w-4 text-green-600 dark:text-green-400" />
              <AlertDescription>
                <strong className="text-green-700 dark:text-green-300">Article processed successfully!</strong>
                <div className="mt-3 space-y-2">
                  <div className="font-mono text-xs bg-muted px-3 py-2 rounded border">
                    Session ID: {processingState.sessionId}
                  </div>
                  {processingState.executionTime && (
                    <p className="text-sm text-muted-foreground">
                      ⚡ Completed in {processingState.executionTime.toFixed(2)} seconds
                    </p>
                  )}
                  <p className="text-sm text-green-700 dark:text-green-300">
                    ✉️ Check your email for the AI summary. Data saved to Google Sheets.
                  </p>
                </div>
              </AlertDescription>
            </Alert>
          )}

          {processingState.error && (
            <Alert variant="destructive">
              <AlertCircle className="h-4 w-4" />
              <AlertDescription>
                <strong>Processing failed</strong>
                <p className="mt-1.5 text-sm">{processingState.error}</p>
                <p className="text-xs mt-2 opacity-90">
                  💡 Tip: Check if the backend server is running on port 8000
                </p>
              </AlertDescription>
            </Alert>
          )}
        </CardContent>
      </Card>
    </div>
  );
}