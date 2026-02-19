from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
from dotenv import load_dotenv
from rag import RAGSystem
from pydantic import BaseModel

# Load environment variables
load_dotenv()

app = FastAPI(title="Gemini RAG Chatbot")

# CORS setup
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global RAG System instance
rag_system = None

@app.on_event("startup")
async def startup_event():
    global rag_system
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        print("Warning: GOOGLE_API_KEY not found in environment variables.")
    rag_system = RAGSystem(api_key=api_key)

@app.get("/")
def read_root():
    return {"message": "Gemini RAG Chatbot API is running"}

# @app.post("/upload")
# async def upload_document(file: UploadFile = File(...)):
#     if not rag_system:
#         raise HTTPException(status_code=500, detail="RAG System not initialized")

#     if file.content_type != "application/pdf":
#         raise HTTPException(status_code=400, detail="Only PDF files are supported")

#     try:
#         UPLOAD_DIR = "uploads"
#         os.makedirs(UPLOAD_DIR, exist_ok=True)

#         content = await file.read()

#         file_path = os.path.join(UPLOAD_DIR, file.filename)

#         # Save file locally
#         with open(file_path, "wb") as f:
#             f.write(content)

#         num_chunks = rag_system.ingest_pdf(content, file.filename)

#         return {
#             "filename": file.filename,
#             "chunks_processed": num_chunks,
#             "message": "File stored persistently"
#         }

#     except Exception as e:
#         raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not rag_system:
        raise HTTPException(status_code=500, detail="RAG System not initialized")

    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    try:
        UPLOAD_DIR = "uploads"
        os.makedirs(UPLOAD_DIR, exist_ok=True)

        # Read uploaded file
        content = await file.read()

        # Save file locally
        file_path = os.path.join(UPLOAD_DIR, file.filename)
        with open(file_path, "wb") as f:
            f.write(content)

        # ✅ Pass file path to ingest_pdf
        num_chunks = rag_system.ingest_pdf(file_path)

        # Return clear message based on chunks ingested
        if num_chunks == 0:
            return {
                "filename": file.filename,
                "chunks_processed": 0,
                "message": "File was not processed. Possibly empty or unsupported PDF."
            }

        return {
            "filename": file.filename,
            "chunks_processed": num_chunks,
            "message": "File stored persistently"
        }

    except Exception as e:
        print(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


class ChatRequest(BaseModel):
    query: str

@app.post("/chat")
async def chat_with_doc(request: ChatRequest):
    print(request.query)
    if not rag_system:
        raise HTTPException(status_code=500, detail="RAG System not initialized")
    try:
        print("Querying RAG system...")
        response = rag_system.query(request.query)
        print(response)
        return {"response": response}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
