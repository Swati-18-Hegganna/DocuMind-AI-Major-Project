
from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pypdf import PdfReader
from docx import Document
from io import BytesIO
from dotenv import load_dotenv
from google import genai
import os

from database import SessionLocal, Document as StoredDocument

# Load environment variables
load_dotenv()

# Gemini configuration
API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = "gemini-3.5-flash-lite"

client = genai.Client(api_key=API_KEY) if API_KEY else None

# FastAPI application
app = FastAPI(title="DocuMind AI")

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://documind-ai-seven-iota.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Request models
class AskRequest(BaseModel):
    document_text: str
    question: str


class SummaryRequest(BaseModel):
    document_text: str


# Home endpoint
@app.get("/")
def home():
    return {"message": "DocuMind AI backend is running"}


# Health endpoint
@app.get("/health")
def health():
    return {"status": "healthy"}


# Upload document endpoint
@app.post("/upload")
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    filename = file.filename or ""

    if not filename.lower().endswith((".pdf", ".docx")):
        raise HTTPException(
            status_code=400,
            detail="Only PDF and DOCX files are supported."
        )

    try:
        contents = await file.read()

        if filename.lower().endswith(".pdf"):
            reader = PdfReader(BytesIO(contents))
            extracted_text = "\n".join(
                page.extract_text() or "" for page in reader.pages
            )
        else:
            document = Document(BytesIO(contents))
            extracted_text = "\n".join(
                paragraph.text for paragraph in document.paragraphs
            )

        if not extracted_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No readable text found in the document."
            )

        saved_document = StoredDocument(
            filename=filename,
            extracted_text=extracted_text
        )

        db.add(saved_document)
        db.commit()
        db.refresh(saved_document)

        return {
            "id": saved_document.id,
            "filename": filename,
            "message": "Document uploaded successfully",
            "total_characters": len(extracted_text),
            "extracted_text": extracted_text
        }

    except HTTPException:
        raise

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(e)}"
        )


# Get all saved documents
@app.get("/documents")
def get_documents(db: Session = Depends(get_db)):
    documents = (
        db.query(StoredDocument)
        .order_by(desc(StoredDocument.id))
        .all()
    )

    return [
        {
            "id": document.id,
            "filename": document.filename,
            "total_characters": len(document.extracted_text),
        }
        for document in documents
    ]


# Get one saved document
@app.get("/documents/{document_id}")
def get_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    document = (
        db.query(StoredDocument)
        .filter(StoredDocument.id == document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return {
        "id": document.id,
        "filename": document.filename,
        "extracted_text": document.extracted_text,
        "total_characters": len(document.extracted_text)
    }


# Delete a saved document
@app.delete("/documents/{document_id}")
def delete_document(
    document_id: int,
    db: Session = Depends(get_db)
):
    document = (
        db.query(StoredDocument)
        .filter(StoredDocument.id == document_id)
        .first()
    )

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    db.delete(document)
    db.commit()

    return {"message": "Document deleted successfully"}


# AI question answering
@app.post("/ask")
async def ask_question(request: AskRequest):
    if not client:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is not configured."
        )

    if not request.document_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Document text is empty."
        )

    try:
        prompt = f"""
        Answer the user's question using the document below.

        If the answer is not available in the document,
        clearly say that it is not mentioned.

        DOCUMENT:
        {request.document_text}

        QUESTION:
        {request.question}
        """

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return {
            "answer": response.text or "No answer generated."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"AI question failed: {str(e)}"
        )


# AI document summary
@app.post("/summarize")
async def summarize_document(request: SummaryRequest):
    if not client:
        raise HTTPException(
            status_code=500,
            detail="Gemini API key is not configured."
        )

    if not request.document_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Document text is empty."
        )

    try:
        prompt = f"""
        Create a clear and structured summary of this document.
        Include:
        1. Main topic
        2. Important points
        3. Key findings
        4. Conclusion

        DOCUMENT:
        {request.document_text}
        """

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=prompt
        )

        return {
            "summary": response.text or "No summary generated."
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Summary generation failed: {str(e)}"
        )
