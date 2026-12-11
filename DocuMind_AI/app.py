import streamlit as st
import pandas as pd
import plotly.express as px
from documind.ingestion import extract_text
from documind.engine import DocumentStore, summarize_text, compare_documents, extract_keywords
from documind.reporting import build_report

st.set_page_config(page_title="DocuMind AI", page_icon="🧠", layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
:root { --ink:#17233c; --muted:#65728a; --accent:#6257e8; }
.block-container {padding-top:1.4rem; padding-bottom:3rem; max-width:1450px;}
.hero {padding:28px 32px;border-radius:22px;background:linear-gradient(120deg,#171d3c,#343078 60%,#6257e8);color:white;margin-bottom:22px;}
.hero h1 {font-size:2.25rem;margin:0 0 8px 0;}
.hero p {color:#e4e6ff;margin:0;font-size:1.02rem;}
.metric-card {background:#f5f6fc;border:1px solid #e6e8f4;padding:16px;border-radius:15px;}
.small-muted {color:#778198;font-size:.88rem;}
.stTabs [data-baseweb="tab-list"] {gap:12px;}
.stTabs [data-baseweb="tab"] {height:48px;border-radius:10px 10px 0 0;}
div[data-testid="stChatMessage"] {border-radius:14px;}
</style>
<div class="hero">
  <h1>🧠 DocuMind AI</h1>
  <p>Turn scattered documents into searchable, explainable knowledge.</p>
</div>
""", unsafe_allow_html=True)

if "store" not in st.session_state:
    st.session_state.store = DocumentStore()
if "chat" not in st.session_state:
    st.session_state.chat = []

store = st.session_state.store

with st.sidebar:
    st.markdown("## Workspace")
    st.caption("Knowledge intelligence platform")
    uploaded = st.file_uploader("Add documents", type=["pdf","docx","txt"], accept_multiple_files=True)
    if st.button("＋ Process uploaded documents", use_container_width=True, type="primary", disabled=not uploaded):
        added, skipped = 0, []
        progress = st.progress(0)
        for i, f in enumerate(uploaded):
            try:
                raw = extract_text(f.getvalue(), f.name)
                store.add_document(f.name, raw)
                added += 1
            except Exception as e:
                skipped.append(f"{f.name}: {e}")
            progress.progress((i+1)/len(uploaded))
        st.success(f"Processed {added} document(s).")
        for msg in skipped: st.warning(msg)
    st.divider()
    st.markdown("### Library")
    st.write(f"**{len(store.documents)}** documents indexed")
    for name, doc in store.documents.items():
        st.caption(f"📄 {name} · {len(doc['text'].split()):,} words")
    if store.documents and st.button("Clear workspace", use_container_width=True):
        store.clear()
        st.session_state.chat = []
        st.rerun()
    st.divider()
    st.caption("Privacy-first demo: uploaded files are processed in this local app session. No cloud AI API is required.")

if not store.documents:
    c1,c2,c3 = st.columns(3)
    c1.metric("Document formats", "PDF · DOCX · TXT")
    c2.metric("Core intelligence", "Search + Q&A")
    c3.metric("Deployment", "Local / Cloud")
    st.info("Upload one or more documents from the left sidebar to begin. You can also try the included sample documents.")
    if st.button("Load sample documents"):
        from pathlib import Path
        for p in Path("sample_documents").glob("*.txt"):
            store.add_document(p.name, p.read_text(encoding="utf-8"))
        st.rerun()
    st.markdown("### Platform capabilities")
    a,b,c,d = st.columns(4)
    a.markdown("**🔎 Knowledge search**\n\nFind relevant passages across the entire library.")
    b.markdown("**💬 Grounded Q&A**\n\nAnswers are linked to document passages.")
    c.markdown("**📊 Document insights**\n\nExplore topics, keywords and document statistics.")
    d.markdown("**⚖️ Compare documents**\n\nDiscover shared and unique themes.")
    st.stop()

tab_chat, tab_search, tab_insights, tab_compare, tab_export = st.tabs([
    "💬 Ask DocuMind", "🔎 Search", "📊 Insights", "⚖️ Compare", "📥 Reports"
])

with tab_chat:
    st.subheader("Ask questions across your knowledge library")
    st.caption("The answer engine retrieves relevant passages and builds an extractive response. Always verify important conclusions against the cited source.")
    for item in st.session_state.chat:
        with st.chat_message(item["role"]):
            st.markdown(item["content"])
            if item.get("sources"):
                with st.expander("View supporting passages"):
                    for s in item["sources"]:
                        st.markdown(f"**{s['document']} · relevance {s['score']:.2f}**")
                        st.write(s["text"])
    prompt = st.chat_input("Ask a question about your uploaded documents...")
    if prompt:
        st.session_state.chat.append({"role":"user","content":prompt})
        hits = store.search(prompt, top_k=5)
        if hits and hits[0]["score"] > 0:
            answer = "Here are the most relevant findings from your documents:\n\n"
            for i,h in enumerate(hits[:3],1):
                answer += f"{i}. {h['text'].strip()}\n\n"
            answer += "This response is grounded in retrieved passages rather than an external source."
        else:
            answer = "I couldn't find a sufficiently relevant passage in the current library. Try different keywords or add a document that covers this topic."
        st.session_state.chat.append({"role":"assistant","content":answer,"sources":hits[:5]})
        st.rerun()

with tab_search:
    st.subheader("Semantic-style knowledge search")
    query = st.text_input("Search your documents", placeholder="e.g. project risks, customer retention, security controls")
    topk = st.slider("Number of results", 1, 10, 5)
    if query:
        hits = store.search(query, top_k=topk)
        for h in hits:
            with st.container(border=True):
                st.markdown(f"**{h['document']}**")
                st.progress(min(1.0,max(0.0,h["score"])), text=f"Relevance score: {h['score']:.2f}")
                st.write(h["text"])

with tab_insights:
    st.subheader("Knowledge library overview")
    rows = []
    for name, doc in store.documents.items():
        words = len(doc["text"].split())
        rows.append({"Document":name,"Words":words,"Characters":len(doc["text"]),"Chunks":len(doc["chunks"])})
    df = pd.DataFrame(rows)
    m1,m2,m3 = st.columns(3)
    m1.metric("Documents",len(df))
    m2.metric("Total words",f"{df['Words'].sum():,}")
    m3.metric("Indexed passages",int(df["Chunks"].sum()))
    left,right = st.columns([1.2,1])
    with left:
        st.plotly_chart(px.bar(df,x="Document",y="Words",title="Document size by word count",color="Words"),use_container_width=True)
    with right:
        st.plotly_chart(px.pie(df,names="Document",values="Words",title="Share of library content"),use_container_width=True)
    st.dataframe(df,use_container_width=True,hide_index=True)
    all_text = "\n".join(d["text"] for d in store.documents.values())
    st.markdown("### Key themes")
    st.write(", ".join(extract_keywords(all_text, 18)) or "Not enough text to extract themes.")

with tab_compare:
    st.subheader("Compare documents")
    names = list(store.documents.keys())
    if len(names) < 2:
        st.info("Upload at least two documents to compare them.")
    else:
        selected = st.multiselect("Choose documents to compare",names,default=names[:2],max_selections=5)
        if len(selected) >= 2 and st.button("Generate comparison",type="primary"):
            result = compare_documents({n:store.documents[n]["text"] for n in selected})
            st.markdown("#### Shared themes")
            st.write(", ".join(result["shared"]) or "No strong shared keywords found.")
            st.markdown("#### Distinctive themes")
            for n, words in result["unique"].items():
                st.markdown(f"**{n}:** {', '.join(words) or 'No distinctive keywords'}")
            st.markdown("#### Comparison matrix")
            st.dataframe(pd.DataFrame(result["matrix"]).set_index("Document"),use_container_width=True)

with tab_export:
    st.subheader("Export an analysis report")
    st.write("Create a downloadable report containing document statistics, extracted themes and summaries.")
    if st.button("Build report",type="primary"):
        report = build_report(store.documents)
        st.download_button("⬇ Download report (.md)",report,file_name="documind_analysis_report.md",mime="text/markdown")
    st.markdown("### Document summaries")
    for name, doc in store.documents.items():
        with st.expander(name):
            st.write(summarize_text(doc["text"]))
            st.caption("Extractive summary generated from the document text.")
