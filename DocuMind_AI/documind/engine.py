import re
from collections import Counter
from sklearn.feature_extraction.text import TfidfVectorizer, ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity

def chunk_text(text, size=180, overlap=35):
    words = text.split()
    if not words: return []
    chunks=[]
    step=max(1,size-overlap)
    for start in range(0,len(words),step):
        part=" ".join(words[start:start+size])
        if part: chunks.append(part)
        if start+size >= len(words): break
    return chunks

class DocumentStore:
    def __init__(self):
        self.documents={}
        self._chunks=[]
        self._vectorizer=None
        self._matrix=None

    def add_document(self,name,text):
        if not text or not text.strip(): raise ValueError("Document contains no text.")
        self.documents[name]={"text":text,"chunks":chunk_text(text)}
        self._reindex()

    def clear(self):
        self.documents.clear()
        self._reindex()

    def _reindex(self):
        self._chunks=[]
        for name,doc in self.documents.items():
            for index,chunk in enumerate(doc["chunks"]):
                self._chunks.append({"document":name,"index":index,"text":chunk})
        if not self._chunks:
            self._vectorizer=None; self._matrix=None; return
        self._vectorizer=TfidfVectorizer(stop_words="english",ngram_range=(1,2),max_features=30000)
        try:
            self._matrix=self._vectorizer.fit_transform([x["text"] for x in self._chunks])
        except ValueError:
            self._vectorizer=None; self._matrix=None

    def search(self,query,top_k=5):
        if not self._chunks or self._vectorizer is None: return []
        q=self._vectorizer.transform([query])
        scores=cosine_similarity(q,self._matrix).flatten()
        ids=scores.argsort()[::-1][:top_k]
        return [{**self._chunks[i],"score":float(scores[i])} for i in ids]

def extract_keywords(text, limit=12):
    words=re.findall(r"[A-Za-z][A-Za-z0-9_-]{2,}",text.lower())
    counts=Counter(w for w in words if w not in ENGLISH_STOP_WORDS)
    return [w for w,_ in counts.most_common(limit)]

def summarize_text(text, max_sentences=5):
    sentences=re.split(r"(?<=[.!?])\s+",re.sub(r"\s+"," ",text.strip()))
    sentences=[s for s in sentences if len(s.split())>5]
    if len(sentences)<=max_sentences: return " ".join(sentences)
    vocab=extract_keywords(text,40)
    ranked=[]
    for i,s in enumerate(sentences):
        tokens=re.findall(r"[A-Za-z]{3,}",s.lower())
        score=sum(1 for t in tokens if t in vocab)/max(1,len(tokens)) + (0.15 if i==0 else 0)
        ranked.append((score,i,s))
    chosen=sorted(sorted(ranked,reverse=True)[:max_sentences],key=lambda x:x[1])
    return " ".join(x[2] for x in chosen)

def compare_documents(docs):
    names=list(docs)
    keyword_sets={n:set(extract_keywords(t,30)) for n,t in docs.items()}
    shared=set.intersection(*keyword_sets.values()) if keyword_sets else set()
    unique={}
    for n,words in keyword_sets.items():
        other=set.union(*(v for k,v in keyword_sets.items() if k!=n))
        unique[n]=sorted(words-other)[:12]
    matrix=[]
    for n in names:
        row={"Document":n}
        for m in names:
            a=" ".join(sorted(keyword_sets[n])); b=" ".join(sorted(keyword_sets[m]))
            row[m]=round(len(keyword_sets[n]&keyword_sets[m])/max(1,len(keyword_sets[n]|keyword_sets[m])),2)
        matrix.append(row)
    return {"shared":sorted(shared)[:20],"unique":unique,"matrix":matrix}
