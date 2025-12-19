import express from 'express';
import cors from 'cors';

const app = express();
const PORT = 8000;

app.use(cors());
app.use(express.json());

// Mock detection function
function mockDetection(text) {
  const sentences = text.match(/[^.!?]+[.!?]+/g) || [text];

  const sentenceResults = sentences.map((sentence, index) => {
    // Generate semi-random confidence based on sentence characteristics
    let confidence = 0;
    const lowerSentence = sentence.toLowerCase();

    // Simple heuristics for demo purposes
    if (lowerSentence.includes('ai') || lowerSentence.includes('model') ||
        lowerSentence.includes('generate') || lowerSentence.includes('system')) {
      confidence = 60 + Math.random() * 30; // 60-90%
    } else if (lowerSentence.includes('however') || lowerSentence.includes('furthermore') ||
               lowerSentence.includes('moreover') || lowerSentence.includes('therefore')) {
      confidence = 40 + Math.random() * 40; // 40-80%
    } else if (sentence.length > 100) {
      confidence = 30 + Math.random() * 40; // 30-70%
    } else {
      confidence = 10 + Math.random() * 30; // 10-40%
    }

    let label = 'human';
    if (confidence >= 70) label = 'ai-high';
    else if (confidence >= 50) label = 'ai-medium';
    else if (confidence >= 30) label = 'ai-low';

    const startIndex = text.indexOf(sentence);

    return {
      text: sentence.trim(),
      confidence: parseFloat(confidence.toFixed(2)),
      start_index: startIndex,
      end_index: startIndex + sentence.length,
      label: label
    };
  });

  // Calculate overall score
  const totalChars = sentenceResults.reduce((sum, s) => sum + s.text.length, 0);
  const overallScore = sentenceResults.reduce((sum, s) => {
    return sum + (s.text.length / totalChars) * s.confidence;
  }, 0);

  const aiSentenceCount = sentenceResults.filter(s => s.confidence >= 30).length;

  let overallLabel = 'human';
  if (overallScore >= 70) overallLabel = 'ai';
  else if (overallScore >= 30) overallLabel = 'mixed';

  return {
    overall_score: parseFloat(overallScore.toFixed(2)),
    overall_label: overallLabel,
    sentence_count: sentenceResults.length,
    ai_sentence_count: aiSentenceCount,
    sentences: sentenceResults,
    model_used: 'mock-roberta-base-openai-detector',
    processing_time: 0.05 + Math.random() * 0.2
  };
}

// API Routes
app.post('/api/v1/detect', (req, res) => {
  const { text, model } = req.body;

  if (!text || text.trim().length === 0) {
    return res.status(400).json({ detail: 'Text cannot be empty' });
  }

  if (text.length > 50000) {
    return res.status(400).json({ detail: 'Text exceeds maximum length of 50,000 characters' });
  }

  const result = mockDetection(text);
  res.json(result);
});

app.get('/api/v1/models', (req, res) => {
  res.json({
    models: [
      {
        id: 'roberta-base',
        name: 'RoBERTa Base OpenAI Detector',
        description: 'Fast, accurate detection for GPT-2/GPT-3 style text',
        default: true
      },
      {
        id: 'roberta-large',
        name: 'RoBERTa Large OpenAI Detector',
        description: 'More accurate but slower detection',
        default: false
      }
    ]
  });
});

app.get('/api/v1/health', (req, res) => {
  res.json({
    status: 'healthy',
    model_loaded: true
  });
});

app.get('/', (req, res) => {
  res.json({
    name: 'LLM Text Detection API (Mock)',
    version: '1.0.0',
    docs: '/docs',
    health: '/api/v1/health'
  });
});

app.listen(PORT, () => {
  console.log(`Mock backend server running on http://localhost:${PORT}`);
  console.log(`API available at http://localhost:${PORT}/api/v1`);
});
