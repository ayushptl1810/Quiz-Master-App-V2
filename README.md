# Vue.js + Flask Project

This project consists of a Vue.js frontend and Flask backend.

## Project Structure

```
.
├── frontend/          # Vue.js frontend application
└── backend/          # Flask backend application
```

## Setup Instructions

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start development server:
   ```bash
   npm run dev
   ```

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Start Flask server:
   ```bash
   flask run
   ```

## Development

- Frontend runs on: http://localhost:5173
- Backend runs on: http://localhost:5000
