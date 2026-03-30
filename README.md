# PDF Summarizer AI

An intelligent PDF summarization application powered by LangChain and Groq's advanced language models. Extract key insights from large PDF documents with multiple summarization strategies and an intuitive web interface.

## ✨ Features

- **Multiple Summarization Strategies**: 
  - `stuff` - Direct summarization for smaller documents
  - `map_reduce` - Efficient summarization of large documents
  - `refine` - Iterative refinement for nuanced summaries

- **Intelligent Processing**:
  - Automatic text chunking with configurable overlap
  - Context preservation across chunks
  - Custom prompt templates support

- **Modern Architecture**:
  - FastAPI backend with CORS support
  - Streamlit frontend with responsive UI
  - REST API for programmatic access
  - Production-ready deployment structure

- **Advanced LLM Integration**:
  - Powered by Groq's fast inference API
  - Configurable temperature and model selection
  - Token-efficient text processing with tiktoken

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- Groq API key (get it from [console.groq.com](https://console.groq.com))

### Installation

1. **Clone and setup**:
```bash
git clone <repo-url>
cd PDFSummarizer
python -m venv venv
```

2. **Activate virtual environment**:
   - Windows: `venv\Scripts\activate`
   - macOS/Linux: `source venv/bin/activate`

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment**:
Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

### Running the Application

#### Option 1: Frontend (Recommended)
```bash
streamlit run frontend/app.py
```
Then open your browser to the displayed URL (typically `http://localhost:8501`)

#### Option 2: Backend API
```bash
uvicorn app.api:app --reload
```
API will be available at `http://localhost:8000`
- Interactive API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

## 📁 Project Structure

```
PDFSummarizer/
├── app/
│   ├── __init__.py          # Package initialization
│   ├── api.py               # FastAPI application and endpoints
│   └── service.py           # Core PDFSummarizer class
├── frontend/
│   └── app.py               # Streamlit user interface
├── requirements.txt         # Python dependencies
├── .env                     # Environment variables (create this)
└── README.md               # This file
```

## 🔧 Configuration

### PDFSummarizer Parameters

```python
summarizer = PDFSummarizer(
    model_name="llama-3.1-8b-instant",  # Groq model
    temperature=0,                       # 0 = deterministic, 1 = creative
    chunk_size=1000,                     # Characters per chunk
    chunk_overlap=200                    # Overlap for context
)
```

### Available Groq Models
- `llama-3.1-8b-instant`
- `mixtral-8x7b-32768`
- `gemma-7b-it`
- And others from your Groq account

## 📚 API Endpoints

### POST `/summarize`
Summarize an uploaded PDF.

**Request**:
```bash
curl -X POST "http://localhost:8000/summarize" \
  -F "file=@document.pdf" \
  -F "method=map_reduce"
```

**Parameters**:
- `file` (required): PDF file to summarize
- `method` (optional): `stuff`, `map_reduce`, or `refine` (default: `map_reduce`)
- `custom_prompts` (optional): Custom summarization prompts

**Response**:
```json
{
  "summary": "The document discusses...",
  "method": "map_reduce",
  "pages_processed": 15
}
```

### GET `/health`
Health check endpoint.

**Response**:
```json
{
  "status": "ok"
}
```

## 🎯 Usage Examples

### Python Script
```python
from app.service import PDFSummarizer

summarizer = PDFSummarizer()
summary = summarizer.summarize("path/to/document.pdf", method="map_reduce")
print(summary)
```

### Web Interface
1. Open Streamlit app
2. Click "Browse files" and select your PDF
3. Choose summarization method
4. Click "Summarize" and wait for results
5. Copy or download the summary


## 📦 Dependencies

Key packages:
- **FastAPI**: Modern web framework
- **Streamlit**: UI framework
- **LangChain**: LLM orchestration
- **Groq**: Fast inference API
- **PyPDF**: PDF text extraction
- **tiktoken**: Token counting

See `requirements.txt` for complete list and versions.

## 👤 Author

**Hiba Chabbouh**

- GitHub: [@hibachabbouh](https://github.com/hibachabbouh)
- LinkedIn: [Hiba Chabbouh](https://www.linkedin.com/in/hiba-chabbouh/)
