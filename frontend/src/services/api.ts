/**
 * API client for LLM text detection backend.
 */
import axios, { AxiosInstance } from 'axios';
import { DetectionRequest, DetectionResult, ModelsResponse, HealthResponse } from '../types/detection';

// Get API URL from environment variables
const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const API_VERSION = import.meta.env.VITE_API_VERSION || 'v1';

// Create axios instance
const apiClient: AxiosInstance = axios.create({
  baseURL: `${API_URL}/api/${API_VERSION}`,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 60000, // 60 second timeout
});

/**
 * Analyze text for AI-generated content.
 * @param text - Text to analyze
 * @param model - Optional model to use (default: roberta-base)
 * @returns Detection result with sentence-level analysis
 */
export const analyzeText = async (
  text: string,
  model?: string
): Promise<DetectionResult> => {
  const request: DetectionRequest = {
    text,
    model: model || 'roberta-base',
  };

  const response = await apiClient.post<DetectionResult>('/detect', request);
  return response.data;
};

/**
 * Get available detection models.
 * @returns List of available models
 */
export const getModels = async (): Promise<ModelsResponse> => {
  const response = await apiClient.get<ModelsResponse>('/models');
  return response.data;
};

/**
 * Check API health status.
 * @returns Health status
 */
export const checkHealth = async (): Promise<HealthResponse> => {
  const response = await apiClient.get<HealthResponse>('/health');
  return response.data;
};

export default {
  analyzeText,
  getModels,
  checkHealth,
};
