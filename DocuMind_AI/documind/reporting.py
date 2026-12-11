from datetime import datetime, timezone
from .engine import extract_keywords, summarize_text

def build_report(documents):
    lines=["# DocuMind AI – Knowledge Analysis Report","",
           f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}","",
           f"Documents analyzed: **{len(documents)}**",""]
    for name,doc in documents.items():
        lines += [f"## {name}","",
                  f"- Words: {len(doc['text'].split()):,}",
                  f"- Characters: {len(doc['text']):,}",
                  f"- Indexed chunks: {len(doc['chunks'])}","",
                  "### Extractive summary","",summarize_text(doc["text"]),"",
                  "### Key terms","",", ".join(extract_keywords(doc["text"],15)),""]
    lines += ["---","Generated locally by DocuMind AI."]
    return "\n".join(lines)
