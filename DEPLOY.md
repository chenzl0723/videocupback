# Deployment Guide

## Docker Deployment (Recommended)

This project is containerized using Docker, making it easy to deploy on any server.

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/)
- [Docker Compose](https://docs.docker.com/compose/install/)

### Steps

1.  **Clone the repository** to your server.

2.  **Configure Environment Variables**:
    Create a `.env` file in the root directory (same level as `docker-compose.yml`) with your API keys and proxy settings:

    ```env
    OPENAI_API_KEY=your_key_here
    GEMINI_API_KEY=your_key_here
    # Optional Proxy
    HTTP_PROXY=http://host.docker.internal:7890
    HTTPS_PROXY=http://host.docker.internal:7890
    ```

3.  **Build and Run**:

    ```bash
    docker-compose up -d --build
    ```

4.  **Access the Application**:
    - Frontend: `http://localhost:3000` (or your server IP)
    - Backend API: `http://localhost:8000`

### Managing Services

- **Stop services**: `docker-compose down`
- **View logs**: `docker-compose logs -f`
- **Restart services**: `docker-compose restart`

## Manual Deployment

If you prefer not to use Docker, you can run the services manually using `pm2` or `systemd`.

### Backend

1.  Install Python 3.10+ and FFmpeg.
2.  `cd backend`
3.  `pip install -r requirements.txt`
4.  `uvicorn app.main:app --host 0.0.0.0 --port 8000`

### Frontend

1.  Install Node.js 18+.
2.  `cd frontend`
3.  `npm install`
4.  `npm run build`
5.  `npm start`
