import pickle
import os

with open("d:/lenny-growth-assistant - Copy/backend/vectorstore/documents.pkl", "rb") as f:
    documents = pickle.load(f)

# Find first pdf and first transcript
pdf_doc = None
transcript_doc = None

for doc in documents:
    if doc.get("source") and ".pdf" in doc.get("source") and not pdf_doc:
        pdf_doc = doc
    if doc.get("source") == "transcript.md" and not transcript_doc:
        transcript_doc = doc

print("PDF Doc keys:", list(pdf_doc.keys()) if pdf_doc else "None")
print("PDF Doc:", pdf_doc)
print("\nTranscript Doc keys:", list(transcript_doc.keys()) if transcript_doc else "None")
print("Transcript Doc:", transcript_doc)
