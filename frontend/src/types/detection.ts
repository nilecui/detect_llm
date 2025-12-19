/**
 * TypeScript type definitions for LLM detection API.
 */

export interface SentenceResult {
  text: string;
  confidence: number;
  start_index: number;
  end_index: number;
  label: "human" | "ai-low" | "ai-medium" | "ai-high";
}

export interface DetectionResult {
  overall_score: number;
  overall_label: "human" | "mixed" | "ai";
  sentence_count: number;
  ai_sentence_count: number;
  sentences: SentenceResult[];
  model_used: string;
  processing_time: number;
}

export interface DetectionRequest {
  text: string;
  model?: string;
}

export interface ModelInfo {
  id: string;
  name: string;
  description: string;
  default: boolean;
}

export interface ModelsResponse {
  models: ModelInfo[];
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
}
