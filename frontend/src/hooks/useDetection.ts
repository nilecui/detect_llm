/**
 * Custom React hook for text detection functionality.
 */
import { useState } from 'react';
import { DetectionResult } from '../types/detection';
import { analyzeText } from '../services/api';

interface UseDetectionReturn {
  text: string;
  setText: (text: string) => void;
  result: DetectionResult | null;
  loading: boolean;
  error: string | null;
  analyze: (inputText?: string, model?: string) => Promise<void>;
  clear: () => void;
}

/**
 * Hook for managing text detection state and actions.
 * @returns Detection state and functions
 */
export const useDetection = (): UseDetectionReturn => {
  const [text, setText] = useState<string>('');
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  /**
   * Analyze text for AI-generated content.
   * @param inputText - Optional text to analyze (uses state text if not provided)
   * @param model - Optional model to use
   */
  const analyze = async (inputText?: string, model?: string): Promise<void> => {
    const textToAnalyze = inputText || text;

    if (!textToAnalyze.trim()) {
      setError('Please enter some text to analyze');
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const detectionResult = await analyzeText(textToAnalyze, model);
      setResult(detectionResult);
    } catch (err) {
      if (err instanceof Error) {
        setError(err.message);
      } else {
        setError('An error occurred while analyzing the text');
      }
      console.error('Detection error:', err);
    } finally {
      setLoading(false);
    }
  };

  /**
   * Clear all state.
   */
  const clear = (): void => {
    setText('');
    setResult(null);
    setError(null);
  };

  return {
    text,
    setText,
    result,
    loading,
    error,
    analyze,
    clear,
  };
};
