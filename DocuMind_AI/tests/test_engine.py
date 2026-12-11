from documind.engine import DocumentStore, chunk_text, extract_keywords, summarize_text, compare_documents

def test_chunk_text():
    chunks=chunk_text(" ".join(["word"]*400),size=100,overlap=20)
    assert len(chunks)>=4

def test_search_returns_relevant_document():
    store=DocumentStore()
    store.add_document("security.txt","Multi factor authentication protects accounts. Encryption protects stored information.")
    store.add_document("garden.txt","Plants need sunlight and water to grow.")
    hits=store.search("authentication encryption",top_k=2)
    assert hits[0]["document"]=="security.txt"

def test_keywords_and_summary():
    assert "encryption" in extract_keywords("Encryption protects confidential information.")
    assert summarize_text("Encryption protects confidential information. Access control limits use.") 

def test_compare():
    result=compare_documents({"a":"risk security controls","b":"risk security audit"})
    assert "risk" in result["shared"]
