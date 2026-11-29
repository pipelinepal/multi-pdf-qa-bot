# Multi-PDF Q&A Bot

A small web app that answers questions across several PDFs, with sources, using AI.

## What it does
You upload one or more PDFs, ask a question, and the app finds the most relevant parts by meaning (not just matching words) and answers using only those parts. It also shows which files it used. If the answer isn't in the PDFs, it says so.

## How it works
1. Reads each uploaded PDF with pypdf and cuts it into overlapping chunks
2. Turns every chunk and your question into embeddings (numbers that capture meaning) with the Gemini embedding model
3. Picks the 3 chunks closest in meaning to your question
4. Sends only those chunks to Gemini to write the answer
5. Shows the answer and the source files on a Streamlit page

## How to run it
1. Install the libraries: `pip install streamlit requests pypdf`
2. Get a free API key from Google AI Studio
3. Create a file called `key.txt` and paste your key in it (one line, nothing else)
4. Run `streamlit run smart_app.py`
5. Upload your PDFs in the page that opens, type a question, and click Ask

Your API key stays in `key.txt` and is never written in the code.

## Tools used
Python, Streamlit, Gemini API (generation and embeddings), pypdf, JSON

## Notes
- Works with PDFs that contain real text. Scanned PDFs made of images are not supported.
- Every question sends each chunk to be embedded, so it is best for small and medium PDFs.
