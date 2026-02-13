import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

export interface ArticleProcessRequest {
  email: string;
  article_url: string;
  session_id?: string;
}

export interface ArticleProcessResponse {
  status: 'success' | 'error';
  session_id: string;
  message: string;
  timestamp: string;
  result: {
    success: boolean;
    status_code: number;
    data: any;
    execution_time: number;
  };
}

export interface HealthCheckResponse {
  status: string;
  timestamp: string;
  n8n_status: string;
  version: string;
}

// Create axios instance with default configuration
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000, // 2 minutes timeout for processing
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
apiClient.interceptors.request.use(
  (config) => {
    console.log(`Making ${config.method?.toUpperCase()} request to ${config.url}`, config.data);
    return config;
  },
  (error) => {
    console.error('Request interceptor error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
apiClient.interceptors.response.use(
  (response) => {
    console.log(`Response from ${response.config.url}:`, response.data);
    return response;
  },
  (error) => {
    if (error.response) {
      // Server responded with error status
      console.error('API Error:', {
        status: error.response.status,
        data: error.response.data,
        url: error.config?.url,
      });
    } else if (error.request) {
      // Request was made but no response received
      console.error('Network Error:', error.message);
    } else {
      // Something else happened
      console.error('Request Setup Error:', error.message);
    }
    return Promise.reject(error);
  }
);

/**
 * Process an article by sending it to the backend
 */
export const processArticle = async (data: ArticleProcessRequest): Promise<ArticleProcessResponse> => {
  const response = await apiClient.post<ArticleProcessResponse>('/article-processor', data);
  return response.data;
};

/**
 * Check backend and n8n health status
 */
export const checkHealth = async (): Promise<HealthCheckResponse> => {
  const response = await apiClient.get<HealthCheckResponse>('/health');
  return response.data;
};

/**
 * Test connectivity to n8n
 */
export const testConnectivity = async (): Promise<any> => {
  const response = await apiClient.get('/test-connectivity');
  return response.data;
};

// Error handling utilities
export const isApiError = (error: any): error is { response: { data: any; status: number } } => {
  return error && error.response && error.response.data;
};

export const getErrorMessage = (error: any): string => {
  if (isApiError(error)) {
    return error.response.data.message || error.response.data.detail || 'API request failed';
  }
  if (error.request) {
    return 'Unable to connect to the server. Please check if the backend is running.';
  }
  return error.message || 'An unexpected error occurred';
};

export const getErrorStatusCode = (error: any): number | null => {
  return isApiError(error) ? error.response.status : null;
};