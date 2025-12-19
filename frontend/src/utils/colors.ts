/**
 * Color scheme utilities for confidence-based highlighting.
 */

/**
 * Get color based on AI confidence score.
 * @param confidence - AI confidence score (0-100)
 * @returns Hex color code
 */
export const getConfidenceColor = (confidence: number): string => {
  if (confidence >= 70) {
    return '#ff4444'; // High AI confidence - Red
  } else if (confidence >= 50) {
    return '#ff9944'; // Medium AI confidence - Orange
  } else if (confidence >= 30) {
    return '#ffdd44'; // Low AI confidence - Yellow
  } else {
    return '#44ff44'; // Human - Green
  }
};

/**
 * Get opacity based on confidence level.
 * @param confidence - AI confidence score (0-100)
 * @returns Opacity value (0.1-0.8)
 */
export const getConfidenceOpacity = (confidence: number): number => {
  // Map 0-100 to 0.1-0.8 opacity for subtle highlighting
  return 0.1 + (confidence / 100) * 0.7;
};

/**
 * Get background color with opacity for sentence highlighting.
 * @param confidence - AI confidence score (0-100)
 * @returns RGBA color string
 */
export const getConfidenceBackground = (confidence: number): string => {
  const color = getConfidenceColor(confidence);
  const opacity = getConfidenceOpacity(confidence);

  // Convert hex to RGB
  const r = parseInt(color.slice(1, 3), 16);
  const g = parseInt(color.slice(3, 5), 16);
  const b = parseInt(color.slice(5, 7), 16);

  return `rgba(${r}, ${g}, ${b}, ${opacity})`;
};

/**
 * Get label text for confidence score.
 * @param confidence - AI confidence score (0-100)
 * @returns Label string
 */
export const getConfidenceLabel = (confidence: number): string => {
  if (confidence >= 70) {
    return 'AI-generated (High Confidence)';
  } else if (confidence >= 50) {
    return 'AI-generated (Medium Confidence)';
  } else if (confidence >= 30) {
    return 'Possibly AI (Low Confidence)';
  } else {
    return 'Human-written';
  }
};
