/**
 * Main application component for LLM text detection.
 */
import React from 'react';
import { useDetection } from './hooks/useDetection';
import TextInput from './components/TextInput/TextInput';
import ResultsPanel from './components/ResultsPanel/ResultsPanel';
import './App.css';

const App: React.FC = () => {
  const { text, setText, result, loading, error, analyze, clear } = useDetection();

  return (
    <div className="app">
      <header className="app-header">
        <h1>LLM Text Detection</h1>
        <p className="subtitle">
          Detect AI-generated text from GPT, Gemini, Qwen, and other language models
        </p>
      </header>

      <main className="app-main">
        <div className="container">
          <TextInput
            text={text}
            onChange={setText}
            onSubmit={() => analyze()}
            onClear={clear}
            loading={loading}
          />

          {loading && (
            <div className="loading-container">
              <div className="spinner"></div>
              <p>Analyzing text...</p>
            </div>
          )}

          {error && (
            <div className="error-message">
              <strong>Error:</strong> {error}
            </div>
          )}

          {result && !loading && <ResultsPanel result={result} />}
        </div>
      </main>

      <footer className="app-footer">
        <p>
          Powered by <strong>RoBERTa</strong> AI detection model |{' '}
          <a href="https://github.com" target="_blank" rel="noopener noreferrer">
            View on GitHub
          </a>
        </p>
      </footer>
    </div>
  );
};

export default App;
