# Gemini RAG Chatbot

A RAG-based chatbot using Google Gemini and Python (FastAPI) backend with a Next.js frontend.

## Prerequisites
- Python 3.9+
- Node.js 18+
- Google Gemini API Key

## Setup & Run

### 1. Backend (Python)
Navigate to the `backend` folder:
```bash
cd backend
```

Install dependencies:
```bash
pip install -r requirements.txt
```

Set up Environment Variables:
- Rename `.env.example` to `.env`
- Add your `GOOGLE_API_KEY` in the file.

Element:
```bash
# Windows
python main.py

# Or using uvicorn directly
uvicorn main:app --reload
```
The backend runs on `http://localhost:8000`.

### 2. Frontend (Next.js)
Navigate to the `frontend` folder:
```bash
cd frontend
```

Install dependencies (if not already):
```bash
npm install
npm install lucide-react
```

Run the development server:
```bash
npm run dev
```
Open `http://localhost:3000` in your browser.

## Usage
1.  Open the web app.
2.  Click the upload area to select a PDF document.
3.  Wait for the "Ready to Chat!" message.
4.  Type your question in the chat box and send.
