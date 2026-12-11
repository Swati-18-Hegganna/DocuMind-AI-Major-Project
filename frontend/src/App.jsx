
import { useEffect, useState } from "react";
import "./App.css";

const API = "https://documind-ai-major-project.onrender.com";

function App() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);
  const [documents, setDocuments] = useState([]);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState("");
  const [summary, setSummary] = useState("");
  const [chatHistory, setChatHistory] = useState([]);
  const [loading, setLoading] = useState(false);
  const [asking, setAsking] = useState(false);
  const [summarizing, setSummarizing] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Load saved documents from SQLite
  const loadDocuments = async () => {
    try {
      const response = await fetch(`${API}/documents`);

      if (!response.ok) {
        throw new Error("Could not load saved documents.");
      }

      const data = await response.json();
      setDocuments(data);
    } catch (err) {
      setError(err.message);
    }
  };

  // Load documents when the application opens
  useEffect(() => {
    loadDocuments();
  }, []);

  // Upload a document
  const uploadDocument = async () => {
    if (!file) {
      setError("Please select a PDF or DOCX file.");
      return;
    }

    setLoading(true);
    setError("");
    setSuccess("");
    setAnswer("");
    setSummary("");
    setChatHistory([]);

    try {
      const formData = new FormData();
      formData.append("file", file);

      const response = await fetch(`${API}/upload`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Document upload failed.");
      }

      setResult(data);
      setSuccess("Document uploaded and saved successfully!");
      setFile(null);

      await loadDocuments();
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  // Open a saved document
  const openDocument = async (id) => {
    setError("");
    setSuccess("");
    setAnswer("");
    setSummary("");
    setChatHistory([]);
    setQuestion("");

    try {
      const response = await fetch(`${API}/documents/${id}`);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not open document.");
      }

      setResult(data);
      setActivePage("AI Assistant");
      setSuccess("Document opened successfully.");
    } catch (err) {
      setError(err.message);
    }
  };

  // Ask AI a question
  const askQuestion = async () => {
    if (!result || !result.extracted_text) {
      setError("Please upload or open a document first.");
      return;
    }

    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    setAsking(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API}/ask`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          document_text: result.extracted_text,
          question: question,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not get an AI answer.");
      }

      setAnswer(data.answer);

      setChatHistory((previous) => [
        ...previous,
        {
          question: question,
          answer: data.answer,
        },
      ]);

      setQuestion("");
    } catch (err) {
      setError(err.message);
    } finally {
      setAsking(false);
    }
  };

  // Generate AI summary
  const generateSummary = async () => {
    if (!result || !result.extracted_text) {
      setError("Please upload or open a document first.");
      return;
    }

    setSummarizing(true);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API}/summarize`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          document_text: result.extracted_text,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not generate summary.");
      }

      setSummary(data.summary);
    } catch (err) {
      setError(err.message);
    } finally {
      setSummarizing(false);
    }
  };

  // Delete a saved document
  const deleteDocument = async (id) => {
    const confirmed = window.confirm(
      "Are you sure you want to delete this document?"
    );

    if (!confirmed) return;

    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API}/documents/${id}`, {
        method: "DELETE",
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete document.");
      }

      if (result && result.id === id) {
        setResult(null);
        setAnswer("");
        setSummary("");
        setChatHistory([]);
      }

      await loadDocuments();
      setSuccess("Document deleted successfully.");
    } catch (err) {
      setError(err.message);
    }
  };

  const formatDate = (date) => {
    return date ? new Date(date).toLocaleDateString() : "Saved document";
  };

  // Dashboard page
  const renderDashboard = () => (
    <>
      <div className="page-heading">
        <h1>Welcome to DocuMind AI</h1>
        <p>Your intelligent document analysis assistant.</p>
      </div>

      <div className="stats-container">
        <div className="stat-card">
          <h3>Total Documents</h3>
          <h2>{documents.length}</h2>
          <p>Documents saved in database</p>
        </div>

        <div className="stat-card">
          <h3>AI Questions</h3>
          <h2>{chatHistory.length}</h2>
          <p>Questions in this session</p>
        </div>

        <div className="stat-card">
          <h3>Document Status</h3>
          <h2>{result ? "Active" : "Ready"}</h2>
          <p>{result ? result.filename : "Upload a document to begin"}</p>
        </div>
      </div>

      <div className="content-card">
        <h2>Upload Your Document</h2>
        <p>Upload a PDF or DOCX file to start analysing it with AI.</p>

        <div className="upload-area">
          <input
            type="file"
            accept=".pdf,.docx"
            onChange={(event) => {
              setFile(event.target.files[0] || null);
              setError("");
              setSuccess("");
            }}
          />

          {file && <p>Selected file: {file.name}</p>}

          <button
            className="primary-button"
            onClick={uploadDocument}
            disabled={loading}
          >
            {loading ? "Uploading..." : "Upload Document"}
          </button>
        </div>
      </div>

      {result && (
        <div className="content-card">
          <h2>Currently Open Document</h2>
          <h3>{result.filename}</h3>
          <p>
            Total characters: {result.total_characters}
          </p>

          <button
            className="primary-button"
            onClick={() => setActivePage("AI Assistant")}
          >
            Open AI Assistant
          </button>
        </div>
      )}

      <div className="content-card">
        <h2>Recent Documents</h2>

        {documents.length === 0 ? (
          <p>No documents uploaded yet.</p>
        ) : (
          documents.slice(0, 5).map((doc) => (
            <div className="document-row" key={doc.id}>
              <div>
                <h3>{doc.filename}</h3>
                <p>{doc.total_characters} characters</p>
              </div>

              <button onClick={() => openDocument(doc.id)}>
                Open
              </button>
            </div>
          ))
        )}

        <button
          className="secondary-button"
          onClick={() => setActivePage("My Documents")}
        >
          View All Documents
        </button>
      </div>
    </>
  );

  // My Documents page
  const renderDocuments = () => (
    <>
      <div className="page-heading">
        <h1>My Documents</h1>
        <p>View and manage your saved documents.</p>
      </div>

      <div className="content-card">
        <h2>Saved Documents ({documents.length})</h2>

        {documents.length === 0 ? (
          <p>No documents available. Upload your first document.</p>
        ) : (
          documents.map((doc) => (
            <div className="document-row" key={doc.id}>
              <div>
                <h3>{doc.filename}</h3>
                <p>{doc.total_characters} characters</p>
                <p>Document ID: {doc.id}</p>
              </div>

              <div className="document-actions">
                <button onClick={() => openDocument(doc.id)}>
                  Open
                </button>

                <button
                  className="delete-button"
                  onClick={() => deleteDocument(doc.id)}
                >
                  Delete
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </>
  );

  // AI Assistant page
  const renderAssistant = () => (
    <>
      <div className="page-heading">
        <h1>AI Document Assistant</h1>
        <p>Ask questions and generate summaries from your documents.</p>
      </div>

      <div className="content-card">
        <h2>Active Document</h2>

        {result ? (
          <>
            <h3>{result.filename}</h3>
            <p>{result.total_characters} characters extracted</p>
          </>
        ) : (
          <p>No document selected. Upload or open a document first.</p>
        )}

        <button
          className="secondary-button"
          onClick={() => setActivePage("My Documents")}
        >
          Choose Saved Document
        </button>
      </div>

      {result && (
        <>
          <div className="content-card">
            <h2>Ask AI</h2>

            <textarea
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Ask something about your document..."
              rows="4"
            />

            <button
              className="primary-button"
              onClick={askQuestion}
              disabled={asking}
            >
              {asking ? "Thinking..." : "Ask AI"}
            </button>

            {answer && (
              <div className="ai-result">
                <h3>AI Answer</h3>
                <p>{answer}</p>
              </div>
            )}
          </div>

          <div className="content-card">
            <h2>AI Summary</h2>
            <p>Generate a structured summary of your document.</p>

            <button
              className="primary-button"
              onClick={generateSummary}
              disabled={summarizing}
            >
              {summarizing ? "Generating..." : "Generate Summary"}
            </button>

            {summary && (
              <div className="ai-result">
                <h3>Document Summary</h3>
                <p className="preserve-text">{summary}</p>
              </div>
            )}
          </div>

          <div className="content-card">
            <h2>Extracted Document Text</h2>
            <div className="extracted-text">
              {result.extracted_text}
            </div>
          </div>

          {chatHistory.length > 0 && (
            <div className="content-card">
              <h2>Question History</h2>

              {chatHistory.map((item, index) => (
                <div className="history-item" key={index}>
                  <h3>Question {index + 1}</h3>
                  <p><strong>You:</strong> {item.question}</p>
                  <p><strong>AI:</strong> {item.answer}</p>
                </div>
              ))}
            </div>
          )}
        </>
      )}
    </>
  );

  // Settings page
  const renderSettings = () => (
    <>
      <div className="page-heading">
        <h1>Settings</h1>
        <p>Application information and system status.</p>
      </div>

      <div className="content-card">
        <h2>DocuMind AI</h2>
        <p>AI-powered document analysis platform.</p>
        <p>Frontend: React + Vite</p>
        <p>Backend: FastAPI</p>
        <p>Database: SQLite</p>
        <p>AI Model: Gemini</p>
      </div>

      <div className="content-card">
        <h2>Database Information</h2>
        <p>Total saved documents: {documents.length}</p>

        <button
          className="secondary-button"
          onClick={loadDocuments}
        >
          Refresh Document List
        </button>
      </div>
    </>
  );

  return (
    <div className="app-container">
      <aside className="sidebar">
        <div className="brand">
          <h2>DocuMind AI</h2>
          <p>Smart Document Intelligence</p>
        </div>

        <nav className="sidebar-nav">
          {["Dashboard", "My Documents", "AI Assistant", "Settings"].map(
            (page) => (
              <button
                key={page}
                className={
                  activePage === page ? "nav-button active" : "nav-button"
                }
                onClick={() => {
                  setActivePage(page);
                  setError("");
                  setSuccess("");
                }}
              >
                {page}
              </button>
            )
          )}
        </nav>

        <div className="sidebar-footer">
          <p>DocuMind AI</p>
          <small>Document Intelligence Platform</small>
        </div>
      </aside>

      <main className="main-content">
        <header className="topbar">
          <h2>{activePage}</h2>
          <span>AI Document Workspace</span>
        </header>

        <div className="page-content">
          {error && (
            <div className="error-message">
              {error}
              <button onClick={() => setError("")}>×</button>
            </div>
          )}

          {success && (
            <div className="success-message">
              {success}
              <button onClick={() => setSuccess("")}>×</button>
            </div>
          )}

          {activePage === "Dashboard" && renderDashboard()}
          {activePage === "My Documents" && renderDocuments()}
          {activePage === "AI Assistant" && renderAssistant()}
          {activePage === "Settings" && renderSettings()}
        </div>
      </main>
    </div>
  );
}

export default App;
