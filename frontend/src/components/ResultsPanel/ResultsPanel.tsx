/**
 * Results panel displaying detection results.
 */
import React from 'react';
import { DetectionResult } from '../../types/detection';
import AnnotatedText from '../AnnotatedText/AnnotatedText';
import './ResultsPanel.css';

interface ResultsPanelProps {
  result: DetectionResult;
}

const ResultsPanel: React.FC<ResultsPanelProps> = ({ result }) => {
  const getOverallLabelText = (label: string) => {
    switch (label) {
      case 'ai':
        return 'Predominantly AI-Generated';
      case 'mixed':
        return 'Mixed (Human & AI)';
      case 'human':
        return 'Predominantly Human-Written';
      default:
        return label;
    }
  };

  const getOverallLabelClass = (label: string) => {
    return `label-${label}`;
  };

  return (
    <div className="results-panel">
      <div className="results-header">
        <h2>Analysis Results</h2>
      </div>

      <div className="overall-score-card">
        <div className="score-main">
          <div className="score-value">{result.overall_score.toFixed(1)}%</div>
          <div className="score-label">AI Confidence</div>
        </div>
        <div className="score-classification">
          <span className={`classification-badge ${getOverallLabelClass(result.overall_label)}`}>
            {getOverallLabelText(result.overall_label)}
          </span>
        </div>
      </div>

      <div className="stats-grid">
        <div className="stat-item">
          <div className="stat-value">{result.sentence_count}</div>
          <div className="stat-label">Total Sentences</div>
        </div>
        <div className="stat-item">
          <div className="stat-value">{result.ai_sentence_count}</div>
          <div className="stat-label">AI Sentences</div>
        </div>
        <div className="stat-item">
          <div className="stat-value">{result.processing_time.toFixed(2)}s</div>
          <div className="stat-label">Processing Time</div>
        </div>
      </div>

      <div className="legend">
        <h3>Color Legend:</h3>
        <div className="legend-items">
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'rgba(68, 255, 68, 0.4)' }}></span>
            <span>Human-written (&lt;30%)</span>
          </div>
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'rgba(255, 221, 68, 0.4)' }}></span>
            <span>Possibly AI (30-50%)</span>
          </div>
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'rgba(255, 153, 68, 0.4)' }}></span>
            <span>Likely AI (50-70%)</span>
          </div>
          <div className="legend-item">
            <span className="legend-color" style={{ backgroundColor: 'rgba(255, 68, 68, 0.6)' }}></span>
            <span>AI-generated (&gt;70%)</span>
          </div>
        </div>
      </div>

      <div className="annotated-section">
        <h3>Annotated Text:</h3>
        <p className="annotation-hint">Hover over sentences to see confidence scores</p>
        <AnnotatedText sentences={result.sentences} />
      </div>

      <div className="model-info">
        Model used: <strong>{result.model_used}</strong>
      </div>
    </div>
  );
};

export default ResultsPanel;
