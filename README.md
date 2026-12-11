# DocuMind AI – Intelligent Document Analysis System

## 1. Project Overview

DocuMind AI is an AI-powered web application designed to help users upload, understand, and analyze PDF and DOCX documents.

It uses Google's Gemini AI to answer questions about uploaded documents and generate easy-to-understand summaries. The application also stores uploaded documents in an SQLite database for future access.

## 2. Key Features

- Upload PDF and DOCX documents.
- Automatically extract text from uploaded documents.
- Ask questions about documents using AI.
- Generate AI-powered document summaries.
- Store documents using an SQLite database.
- View and reopen previously uploaded documents.
- Delete saved documents.
- Interactive dashboard for document management.

## 3. Technologies Used

### Frontend
- React.js
- Vite
- HTML
- CSS
- JavaScript

### Backend
- Python
- FastAPI
- SQLAlchemy
- SQLite

### AI Integration
- Google Gemini API

### Document Processing
- PyPDF
- Python-docx

## 4. System Architecture

1. The user uploads a PDF or DOCX document through the React frontend.
2. FastAPI receives the uploaded document.
3. The backend extracts text from the document.
4. Extracted text is stored in the SQLite database.
5. Gemini AI processes questions and summary requests.
6. The frontend displays the generated results.

## 5. Project Structure

```text
DocuMind_AI_Major_Project/
│
├── frontend/
│   └── src/
│       ├── App.jsx
│       ├── App.css
│       ├── index.css
│       └── main.jsx
│
├── backend/
│   ├── app.py
│   ├── database.py
│   ├── requirements.txt
│   └── .env
│
├── .gitignore
└── README.md
```

## 6. Installation and Setup

### Backend Setup

Open PowerShell inside the backend folder.

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file inside the backend folder and add:

```env
GEMINI_API_KEY=your_api_key_here
```

Start the backend:

```powershell
python -m uvicorn app:app --reload
```

### Frontend Setup

Open another terminal inside the frontend folder.

```powershell
npm install
npm run dev
```

Open the frontend URL displayed in the terminal.

## 7. How the Application Works

1. Upload a document.
2. The application extracts its text.
3. The extracted content is saved in SQLite.
4. Ask questions about the document.
5. Gemini AI generates relevant answers.
6. Generate a summary of the document.
7. Access or delete saved documents through the dashboard.

## 8. Security

- Keep the Gemini API key private.
- Never upload the `.env` file to GitHub.
- Exclude virtual environment folders from GitHub.
- Use environment variables for API keys.

## 9. Future Enhancements

- User authentication.
- Support for additional document formats.
- Document search functionality.
- Export AI-generated summaries.
- Improved document analytics.

## 10. Project Outcome

DocuMind AI demonstrates the practical integration of Artificial Intelligence, Natural Language Processing, full-stack web development, REST APIs, and database management in an intelligent document analysis system.

## Author

Developed as an AI and Full-Stack Development project.