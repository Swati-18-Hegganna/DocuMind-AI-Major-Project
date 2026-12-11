# DocuMind AI – Intelligent Document Analysis & Knowledge Assistant

A full-stack-style AI/NLP web application for turning a collection of business or academic documents into a searchable knowledge workspace. Built with Streamlit for the interactive web UI and Python NLP/retrieval modules.

## Features
- Multi-file PDF, DOCX and TXT ingestion
- Text extraction and overlapping passage chunking
- TF-IDF retrieval with unigram/bigram matching and relevance scores
- Grounded question answering with supporting source passages
- Keyword/theme extraction and extractive summaries
- Multi-document comparison with shared/distinctive terms and similarity matrix
- Interactive Plotly analytics dashboard
- Downloadable Markdown analysis report
- Sample documents and automated tests
- No paid API key required for the baseline version

## Important technical note
The included baseline uses local information retrieval and extractive NLP. It does **not** call a hosted generative LLM. This makes the project runnable without API credentials and helps keep document content local. The Q&A response shows retrieved passages instead of inventing facts. Scanned PDFs without an embedded text layer require OCR, which is not included in this version.

## Requirements
- Python 3.10–3.13 recommended
- Internet connection for the first-time package installation
- VS Code (recommended)

## Setup on Windows PowerShell
Open PowerShell in the extracted `DocuMind_AI` folder:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

If Python 3.13 is not installed, use `py -m venv .venv` instead of `py -3.13 -m venv .venv`.

Open the local URL printed in the terminal, usually `http://localhost:8501`.

## Quick demo
1. Click **Load sample documents** to load the two included example text files.
2. Open **Ask DocuMind** and ask: `What security controls are recommended?`
3. Open **Search** and search for `risk management`.
4. Open **Insights** to view document analytics and key terms.
5. Open **Compare** and compare the two sample documents.
6. Open **Reports** to create and download a report.

## Project structure
```text
DocuMind_AI/
├── app.py
├── requirements.txt
├── README.md
├── documind/
│   ├── __init__.py
│   ├── ingestion.py
│   ├── engine.py
│   └── reporting.py
├── sample_documents/
│   ├── cybersecurity_policy.txt
│   └── project_delivery_guide.txt
└── tests/
    ├── test_engine.py
    └── test_ingestion.py
```

## Testing
```powershell
python -m pytest -q
```

## Suggested architecture
**Upload → Text Extraction → Chunking → TF-IDF Index → Retrieval → Grounded Answer / Search → Analytics & Report**

## Future enhancements
- Replace or augment TF-IDF with sentence-transformer embeddings and a vector database.
- Add an optional LLM provider with environment-based API key configuration.
- Add OCR for scanned PDFs.
- Add user authentication, persistent database storage and role-based workspaces.
- Add audit logs and document-level access permissions before production deployment.

## Responsible use
This is an educational internship project and prototype, not a certified legal, medical, financial or compliance decision system. Validate important outputs against original documents.
