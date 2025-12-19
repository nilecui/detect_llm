/**
 * Annotated text component with sentence-level highlighting.
 */
import React from 'react';
import { SentenceResult } from '../../types/detection';
import { getConfidenceBackground, getConfidenceLabel } from '../../utils/colors';
import './AnnotatedText.css';

interface AnnotatedTextProps {
  sentences: SentenceResult[];
}

const AnnotatedText: React.FC<AnnotatedTextProps> = ({ sentences }) => {
  if (!sentences || sentences.length === 0) {
    return null;
  }

  return (
    <div className="annotated-text">
      {sentences.map((sentence, index) => (
        <span
          key={index}
          className="sentence"
          style={{
            backgroundColor: getConfidenceBackground(sentence.confidence),
          }}
          title={`${getConfidenceLabel(sentence.confidence)}: ${sentence.confidence.toFixed(1)}%`}
        >
          {sentence.text}{' '}
        </span>
      ))}
    </div>
  );
};

export default AnnotatedText;
