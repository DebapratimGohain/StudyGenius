from io import BytesIO
import fitz
from docx import Document

def extract_file(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        doc = fitz.open(stream=data, filetype="pdf")
        return "\n\n".join(f"[Page {i}]\n{p.get_text('text').strip()}" for i,p in enumerate(doc,1) if p.get_text("text").strip())
    if name.endswith(".docx"):
        doc = Document(BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    if name.endswith(".txt"):
        return data.decode("utf-8", errors="replace")
    raise ValueError("Unsupported file. Upload PDF, DOCX, or TXT.")

def split_text(text, size=8500, overlap=400):
    text=text.strip()
    if len(text)<=size: return [text]
    chunks=[]; start=0
    while start<len(text):
        end=min(len(text),start+size)
        if end<len(text):
            boundary=text.rfind("\n",start,end)
            if boundary>start+size//2: end=boundary
        chunks.append(text[start:end])
        if end>=len(text): break
        start=max(0,end-overlap)
    return chunks
