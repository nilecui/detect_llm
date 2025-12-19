# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**LLM Text Detection System** - A full-stack web application that detects AI-generated text from multiple LLMs (GPT, Gemini, Qwen, etc.) and provides sentence-level annotation showing which parts of long texts are AI-generated.

**Tech Stack:**
- Backend: Python FastAPI + PyTorch + Hugging Face Transformers
- Frontend: React + TypeScript (Vite)
- Detection Model: `roberta-base-openai-detector` from Hugging Face

## Common Development Commands

### Backend

```bash
# Setup environment
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Download required NLTK data (run once)
python -c "import nltk; nltk.download('punkt')"

# Run development server with auto-reload
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run with specific settings
uvicorn app.main:app --reload --port 8000 --log-level debug

# Run tests
pytest                          # All tests
pytest tests/test_detector.py   # Specific test file
pytest -v                       # Verbose output
pytest -k "test_name"          # Run specific test

# Code quality
black app/                      # Format code
flake8 app/                     # Lint code
mypy app/                       # Type checking
```

### Frontend

```bash
# Setup
cd frontend
npm install

# Development server (runs on http://localhost:5173)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview

# Linting and formatting
npm run lint                    # ESLint
npm run format                  # Prettier
```

### Full Stack (Docker)

```bash
# Run both backend and frontend with Docker
docker-compose up --build

# Run in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Architecture Overview

### Backend Architecture

**Request Flow:**
1. Client sends text to `POST /api/v1/detect`
2. `detection.py` endpoint receives request
3. `detection_service.py` orchestrates the pipeline:
   - `text_processor.py` splits text into sentences using NLTK
   - Sentences are batched (16 per batch)
   - `detector.py` runs RoBERTa model inference on each batch
   - Results are aggregated and annotated
4. Response with sentence-level confidence scores returned

**Key Components:**

- **`app/models/detector.py`**: Wraps the RoBERTa model from Hugging Face
  - Loads `roberta-base-openai-detector`
  - Uses singleton pattern for model caching
  - GPU-accelerated if CUDA available
  - Returns probability scores (0-1) for each sentence

- **`app/services/detection_service.py`**: Main business logic
  - Coordinates text processing and model inference
  - Calculates per-sentence confidence scores (0-100%)
  - Computes weighted overall document score
  - Classifies sentences: human, ai-low, ai-medium, ai-high

- **`app/services/text_processor.py`**: Text preprocessing
  - Sentence tokenization using `nltk.sent_tokenize()`
  - Text normalization (whitespace, Unicode)
  - Batching for efficient GPU processing

- **`app/schemas/response.py`**: Pydantic models
  - `DetectionResult`: Overall analysis results
  - `SentenceResult`: Per-sentence annotation with confidence

**Model Singleton Pattern:**
The RoBERTa model is loaded once on application startup and cached in memory. Do not reload the model for each request - use the cached instance from `get_detector()`.

**Confidence Thresholds:**
```python
# Defined in app/core/config.py
AI_HIGH_THRESHOLD = 70      # >70% = AI-generated (high confidence)
AI_MEDIUM_THRESHOLD = 50    # 50-70% = AI-generated (medium confidence)
AI_LOW_THRESHOLD = 30       # 30-50% = Possibly AI (low confidence)
# <30% = Human-written
```

### Frontend Architecture

**Component Hierarchy:**
```
App.tsx
├── TextInput.tsx           # Textarea + submit button
├── ResultsPanel.tsx        # Results container
│   ├── AnnotatedText.tsx   # Sentence highlighting (core feature)
│   └── [Overall score display]
└── [Loading/Error states]
```

**Key Components:**

- **`components/AnnotatedText/AnnotatedText.tsx`**: Core visualization
  - Renders each sentence with color-coded background
  - Color scheme: Green (human) → Yellow → Orange → Red (AI)
  - Opacity indicates confidence level
  - Tooltips show exact confidence percentages

- **`hooks/useDetection.ts`**: State management
  - Manages text input, loading, error, and result states
  - Calls API via `services/api.ts`
  - Provides `analyzeText()` function to components

- **`services/api.ts`**: Backend communication
  - Axios instance configured with base URL from env
  - `analyzeText(text: string)` calls `POST /api/v1/detect`
  - Handles errors and response typing

- **`utils/colors.ts`**: Color scheme logic
  - `getConfidenceColor()`: Maps confidence (0-100) to colors
  - `getConfidenceOpacity()`: Maps confidence to opacity (0.1-0.8)
  - Gradient: Green (#44ff44) → Yellow → Orange → Red (#ff4444)

**State Flow:**
1. User enters text in `TextInput`
2. `useDetection` hook calls API
3. Backend returns `DetectionResult`
4. `AnnotatedText` renders sentences with highlighting
5. `ResultsPanel` shows overall statistics

### API Contract

**Endpoint: `POST /api/v1/detect`**

Request:
```json
{
  "text": "Your text to analyze here.",
  "model": "roberta-base"  // optional
}
```

Response:
```json
{
  "overall_score": 45.3,
  "overall_label": "mixed",
  "sentence_count": 10,
  "ai_sentence_count": 4,
  "model_used": "roberta-base-openai-detector",
  "processing_time": 0.234,
  "sentences": [
    {
      "text": "First sentence.",
      "confidence": 15.2,
      "start_index": 0,
      "end_index": 15,
      "label": "human"
    }
    // ... more sentences
  ]
}
```

**Labels:**
- `human`: confidence < 30%
- `ai-low`: confidence 30-50%
- `ai-medium`: confidence 50-70%
- `ai-high`: confidence > 70%

## Key Design Decisions

### Why RoBERTa-based OpenAI Detector?
- Pre-trained specifically for GPT-2/GPT-3 style text detection
- Good generalization to other LLMs (Gemini, Qwen)
- Self-hosted, no API costs, works offline
- Fast inference (~0.5s for 100 words on GPU)
- Open-source with active community

### Weighted Average for Overall Score
The overall document score uses a **weighted average** based on sentence length, not a simple average. Longer sentences contribute more to the final score because they contain more information. This is implemented in `detection_service.py`:

```python
total_chars = sum(len(s.text) for s in sentences)
weighted_sum = sum((len(s.text) / total_chars) * s.confidence for s in sentences)
overall_score = weighted_sum
```

### Batch Processing Strategy
Sentences are processed in batches of 16 for GPU efficiency:
- Maximizes GPU utilization
- Reduces memory overhead
- Improves throughput for long documents

When modifying batch size (in `config.py`), consider GPU memory constraints.

### Color Scheme Rationale
- **Green to Red gradient**: Intuitive visual language (green=safe/human, red=warning/AI)
- **Opacity variation**: Subtle indication of confidence strength
- **Sentence-level granularity**: Precise annotation for mixed human/AI documents

## Development Workflow

### Adding a New Detection Model

1. Add model name to `backend/app/core/config.py`:
   ```python
   MODELS = {
       "roberta-base": "roberta-base-openai-detector",
       "new-model": "huggingface/new-model-name"
   }
   ```

2. Update `detector.py` if model has different output format

3. Test with various text samples

4. Update `GET /api/v1/models` endpoint to include new model

### Modifying Confidence Thresholds

Edit `backend/app/core/config.py`:
```python
CONFIDENCE_THRESHOLDS = {
    "ai_high": 70,
    "ai_medium": 50,
    "ai_low": 30,
}
```

Update corresponding logic in:
- `detection_service.py` (classification logic)
- `colors.ts` (frontend color mapping)

### Changing Color Scheme

Edit `frontend/src/utils/colors.ts`:
```typescript
export const getConfidenceColor = (confidence: number): string => {
  // Modify color values here
}
```

### Testing Detection Accuracy

Create test samples in `backend/tests/fixtures/`:
- `human_text.txt`: Known human-written text
- `ai_text.txt`: Known AI-generated text
- `mixed_text.txt`: Mixed human/AI text

Run tests:
```bash
pytest tests/test_detector.py -v
```

## Performance Considerations

### Expected Processing Times
- 100 words: ~0.5 seconds
- 500 words: ~1.5 seconds
- 2000 words: ~5 seconds

### GPU vs CPU
The model automatically uses GPU if available (CUDA). CPU fallback is slower (~5-10x).

Check GPU availability:
```python
import torch
print(torch.cuda.is_available())
```

### Memory Management
- Model cache: ~500MB RAM
- Per-request overhead: ~10-50MB depending on text length
- Max text length: 50,000 characters (configurable in `config.py`)

### Optimization Tips
- Keep batch size at 16 for balanced GPU utilization
- Use model quantization for faster CPU inference (future)
- Consider async processing for texts >10,000 words

## Environment Variables

### Backend (`.env`)
```env
HOST=0.0.0.0
PORT=8000
DEBUG=True
MODEL_NAME=roberta-base-openai-detector
MODEL_CACHE_DIR=./model_cache
USE_GPU=True
BATCH_SIZE=16
MAX_TEXT_LENGTH=50000
CORS_ORIGINS=http://localhost:5173
LOG_LEVEL=INFO
```

### Frontend (`.env`)
```env
VITE_API_URL=http://localhost:8000
VITE_API_VERSION=v1
```

## Troubleshooting

### Model Download Issues
If Hugging Face model download fails:
```bash
# Set cache directory manually
export TRANSFORMERS_CACHE=/path/to/cache
# Or in Python:
os.environ['TRANSFORMERS_CACHE'] = '/path/to/cache'
```

### NLTK Data Not Found
Download punkt tokenizer:
```python
import nltk
nltk.download('punkt')
```

### CORS Errors
Ensure backend `CORS_ORIGINS` in `.env` includes frontend URL:
```env
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

Update in `app/main.py` if needed:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS.split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)
```

### Out of Memory (GPU)
Reduce batch size in `backend/app/core/config.py`:
```python
BATCH_SIZE = 8  # Instead of 16
```

## File Modification Patterns

### Adding a New API Endpoint

1. Create endpoint in `backend/app/api/endpoints/detection.py`:
   ```python
   @router.post("/new-endpoint")
   async def new_endpoint(request: NewRequest):
       # Implementation
   ```

2. Add request/response schemas in `backend/app/schemas/`

3. Update tests in `backend/tests/test_api.py`

4. Update frontend API client in `frontend/src/services/api.ts`

### Adding a New Frontend Component

1. Create component in `frontend/src/components/ComponentName/`:
   ```
   ComponentName/
   ├── ComponentName.tsx
   └── ComponentName.module.css
   ```

2. Add types to `frontend/src/types/` if needed

3. Import and use in parent component

## Critical Files Reference

**Backend Core:**
- `app/models/detector.py` - ML model wrapper
- `app/services/detection_service.py` - Main business logic
- `app/api/endpoints/detection.py` - API endpoints
- `app/core/config.py` - Configuration and thresholds

**Frontend Core:**
- `src/components/AnnotatedText/AnnotatedText.tsx` - Highlighting UI
- `src/hooks/useDetection.ts` - State management
- `src/services/api.ts` - Backend communication
- `src/utils/colors.ts` - Color scheme logic

**Configuration:**
- `backend/.env` - Backend environment variables
- `frontend/.env` - Frontend environment variables
- `docker-compose.yml` - Full-stack deployment
