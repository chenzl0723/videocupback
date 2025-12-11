# Video Automation Dashboard (CCG)

A powerful, full-stack video automation platform designed to streamline video analysis, editing, and publishing workflows. Built with Next.js, FastAPI, and AI technologies.

## 🚀 Features

- **Video Analysis**: Automatically analyze YouTube videos using AI (Gemini/OpenAI) to extract summaries, sentiment, viral factors, and recreation strategies.
- **Smart Downloading**: High-speed video downloading with proxy support (`yt-dlp`).
- **Local Upload**: Support for uploading local video files for processing.
- **AI Video Editor**:
  - **Auto Captions**: Automatic speech-to-text and subtitle burning using OpenAI Whisper.
  - **Smart Cuts**: Automated editing strategies (Simple Cut, Speed Up, Remix).
  - **Text-to-Speech (TTS)**: Integrated AI voiceover generation using `edge-tts`.
- **Preview System**: Real-time preview of uploaded and processed videos.
- **Multi-Platform Publishing**: (Simulation) Support for publishing to TikTok, YouTube, and Instagram.

## 🛠 Tech Stack

### Frontend
- **Framework**: Next.js 15 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Icons**: Lucide React
- **HTTP Client**: Axios

### Backend
- **Framework**: FastAPI
- **Language**: Python 3.13
- **Video Processing**: MoviePy, FFmpeg
- **AI/ML**: OpenAI (Whisper, GPT), Google Gemini
- **Database**: SQLite (SQLAlchemy)
- **Task Queue**: BackgroundTasks (FastAPI native)

### Infrastructure
- **Containerization**: Docker, Docker Compose
- **Scripting**: Shell (`start.sh`)

## 🏁 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- FFmpeg (Required for video processing)
- OpenAI API Key & Gemini API Key

### ⚡️ Quick Start (Local)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd ccg
   ```

2. **Configure Environment**
   Create a `.env` file in the `backend` directory:
   ```env
   OPENAI_API_KEY=your_openai_key
   GEMINI_API_KEY=your_gemini_key
   # Optional Proxy for Downloads
   # HTTP_PROXY=http://127.0.0.1:7890
   # HTTPS_PROXY=http://127.0.0.1:7890
   ```

3. **Run the Start Script**
   We provide a one-click startup script for macOS/Linux:
   ```bash
   chmod +x start.sh
   ./start.sh
   ```
   This will:
   - Create a Python virtual environment and install backend dependencies.
   - Install frontend dependencies.
   - Start both Backend (Port 8000) and Frontend (Port 3000).

### 🐳 Docker Deployment

1. **Build and Run**
   ```bash
   docker-compose up --build -d
   ```

2. **Access the App**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000/docs

## 📂 Project Structure

```
ccg/
├── backend/                 # FastAPI Backend
│   ├── app/
│   │   ├── api/            # API Endpoints
│   │   ├── core/           # Config & Database
│   │   ├── models/         # Pydantic & SQL Models
│   │   ├── services/       # Business Logic (Editor, Analyzer, Captions)
│   │   └── main.py         # Entry Point
│   ├── downloads/          # Temp storage for downloads
│   ├── processed_videos/   # Output for edited videos
│   └── requirements.txt
├── frontend/                # Next.js Frontend
│   ├── src/
│   │   ├── app/            # Pages & Components
│   │   └── services/       # API Client
│   └── package.json
├── docker-compose.yml
└── start.sh
```

## 📝 License

MIT License
