import os
import PyPDF2 # You may need to install this again: pip install PyPDF2
import re
import requests
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

# --- Basic Setup ---
app = Flask(__name__, static_folder="static", template_folder="templates")
CORS(app)

# ✅ FIXED: Re-added file upload configuration
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- Keywords for Long Answer Mode ---
long_keywords = [
    "explain in detail", "in detail", "detailed", "elaborate",
    "long answer", "full explanation", "write an essay", "essay",
    "paragraph", "paragraphs", "give details", "expand", "expanded"
]

# --- Helper Functions ---

# ✅ FIXED: Re-added the function to extract text from PDF files
def extract_text_from_pdf(filepath):
    """Opens a PDF file and extracts all text content."""
    try:
        with open(filepath, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            text = "".join(page.extract_text() for page in reader.pages if page.extract_text())
            if not text:
                return "This PDF appears to contain no readable text."
            return text
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
        return "Could not read the content of the PDF file."

def decide_mode(user_input: str):
    text = user_input.lower().strip()
    if any(keyword in text for keyword in long_keywords):
        return "long", None
    return "short", None

def call_ollama_api(prompt, mode, number=None):
    if mode == "short":
        system_message = "You are a friendly and helpful assistant. Answer concisely in one or two sentences."
    else:
        system_message = "You are a helpful academic assistant. Provide a detailed, well-structured explanation."

    payload = {"model": "llama3", "prompt": prompt, "system": system_message, "stream": False}
    
    try:
        response = requests.post("http://127.0.0.1:11434/api/generate", json=payload)
        response.raise_for_status()
        data = response.json()
        return data.get("response", "No content received.").strip()
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to Ollama: {e}")
        return "Error: Could not connect to the Ollama AI server."

# --- API Endpoint ---
@app.route("/analyze", methods=["POST"])
def analyze():
    # ✅ FIXED: Changed from JSON back to form/file handling
    prompt = request.form.get("prompt", "")
    file = request.files.get("file")
    
    full_prompt = prompt

    if file:
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)

        if file.mimetype == 'application/pdf':
            pdf_text = extract_text_from_pdf(filepath)
            full_prompt += f"\n\n--- Content from PDF '{file.filename}' ---\n{pdf_text}"
        elif file.mimetype.startswith('image/'):
            full_prompt += f"\n\n[Note: An image '{file.filename}' was uploaded, but as a text-based AI, I cannot see its content. Please describe the image if you want me to analyze it.]"
    
    mode, number = decide_mode(full_prompt)
    analysis_result = call_ollama_api(full_prompt, mode, number)
    return jsonify({"analysis": analysis_result})

# --- Frontend Route ---
@app.route("/")
def index():
    return render_template("index.html")

# --- Run the App ---
if __name__ == "__main__":
    app.run(debug=True, port=5000)