import streamlit as st
import requests
import math
from pypdf import PdfReader

try:
    key = st.secrets["GEMINI_API_KEY"]
except Exception:
    with open("key.txt") as f:
        key = f.read().strip()

url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash:generateContent"
embed_url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-embedding-001:embedContent"
headers = {"x-goog-api-key": key, "Content-Type": "application/json"}


def embed(text):
    body = {"model": "models/gemini-embedding-001", "content": {"parts": [{"text": text}]}}
    response = requests.post(embed_url, headers=headers, json=body, timeout=60)
    return response.json()["embedding"]["values"]


def similarity(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    size_a = math.sqrt(sum(x * x for x in a))
    size_b = math.sqrt(sum(x * x for x in b))
    return dot / (size_a * size_b)


st.title("Multi-PDF Q&A Bot")

files = st.file_uploader("Upload your PDFs", type="pdf", accept_multiple_files=True)

if files:
    chunks = []
    for f in files:
        reader = PdfReader(f)
        text = ""
        for page in reader.pages:
            text = text + (page.extract_text() or "")
        for start in range(0, len(text), 450):
            chunks.append((f.name, text[start:start + 500]))

    st.write("PDFs loaded:", len(files), "| Chunks:", len(chunks))

    question = st.text_input("Ask a question about your PDFs")

    if st.button("Ask") and question:
        try:
            with st.spinner("Thinking..."):
                question_numbers = embed(question)

                scored = []
                for filename, chunk in chunks:
                    score = similarity(question_numbers, embed(chunk))
                    scored.append((score, filename, chunk))

                scored.sort(reverse=True)
                top_text = ""
                sources = []
                for score, filename, chunk in scored[:3]:
                    top_text = top_text + "[Source: " + filename + "]\n" + chunk + "\n\n"
                    if filename not in sources:
                        sources.append(filename)

                prompt = "Answer using only this text. If the answer is not in it, say so.\n\nText:\n" + top_text + "\nQuestion: " + question
                body = {"contents": [{"parts": [{"text": prompt}]}]}
                response = requests.post(url, headers=headers, json=body, timeout=120)

            if response.status_code == 200:
                data = response.json()
                answer = data["candidates"][0]["content"]["parts"][0]["text"]
                st.write(answer)
                st.write("Sources searched:", ", ".join(sources))
            else:
                st.write("Something went wrong. Status:", response.status_code, "- Google may be busy, try again.")
        except (requests.exceptions.RequestException, KeyError):
            st.write("Google is busy or slow right now. Please try again in a minute.")
