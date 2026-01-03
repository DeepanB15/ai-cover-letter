# 📝 AI Cover Letter Generator

AI-powered cover letter generator using Mistral via Ollama, FastAPI, and Streamlit.

## 🚀 Features

- 📤 Upload resume (PDF/DOCX)
- 🔍 Analyze job descriptions
- ✨ AI-generated cover letters
- ✏️ Edit and customize
- 📄 Professional PDF output

## 🛠️ Tech Stack

- **Backend**: FastAPI + Python
- **Frontend**: Streamlit
- **AI**: Mistral (via Ollama)
- **Containerization**: Docker

## 📦 Installation

### Prerequisites
- Docker & Docker Compose
- VS Code (optional)

### Quick Start

1. **Clone/Create project**
```bash
mkdir ai-cover-letter
cd ai-cover-letter
```

2. **Start services**
```bash
docker-compose up --build -d
```

3. **Pull Mistral model**
```bash
docker exec -it ollama ollama pull mistral
```

4. **Access application**
- Frontend: http://localhost:8501
- Backend API: http://localhost:8000/docs
- Ollama: http://localhost:11434

## 🔧 Development Mode

Run backend and frontend locally:
```bash
# Terminal 1: Start Ollama
docker-compose up ollama -d
docker exec -it ollama ollama pull mistral

# Terminal 2: Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Terminal 3: Frontend
cd frontend
pip install -r requirements.txt
streamlit run app.py
```

## 📋 Workflow

1. Upload Resume → Text extraction
2. Enter Job Details → JD analysis
3. Generate Draft → AI creates cover letter
4. Edit & Review → User customization
5. Generate PDF → Download

## 🐳 Docker Commands
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down

# Rebuild
docker-compose up --build

# Remove volumes
docker-compose down -v
```

## 🤝 Contributing

Contributions welcome! Please open an issue or PR.

## 📄 License

MIT License