from flask import Flask, render_template, request, jsonify
from PyPDF2 import PdfReader
from docx import Document
from io import StringIO
import requests

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/generate', methods=['POST'])
def generate_email():
    try:
        # Get form data
        email_purpose = request.form.get('email_purpose')
        recipient = request.form.get('recipient')
        tone = request.form.get('tone')
        
        # Handle file upload
        file = request.files.get('sop_file')
        sop_text = ""
        
        if file and file.filename:
            filename = file.filename
            
            # Extract text based on file type (same as your Streamlit code)
            if filename.endswith('.pdf'):
                reader = PdfReader(file)
                sop_text = "\n".join(p.extract_text() or "" for p in reader.pages)
            elif filename.endswith('.docx'):
                doc = Document(file)
                sop_text = "\n".join(p.text for p in doc.paragraphs)
            elif filename.endswith('.txt'):
                sop_text = StringIO(
                    file.read().decode("utf-8", errors="ignore")
                ).read()
        
        if not sop_text:
            return jsonify({'error': 'No valid SOP content found'}), 400
        
        # Create prompt
        prompt = f"""
You are a professional corporate email writer.
Use the SOP content below to generate a COMPLETE and WELL-FORMATTED email.

SOP CONTENT:
{sop_text[:1000]}

EMAIL REQUIREMENTS:
- Purpose: {email_purpose}
- Recipient: {recipient}
- Tone: {tone}
- Include Subject line(6–10 words only)
- Concise email body
- Proper greeting
- Clear paragraphs
- Professional closing
- Signature placeholder

STRICT RULES:
- Output ONLY the email
- NO explanations
- NO markdown
"""
        
        # Call Ollama API
        response = requests.post(
            "http://localhost:11434/api/generate",
            json={
                "model": "phi3.5",
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": 400,
                    "temperature": 0.3,
                    "top_p": 0.9
                }
            },
            timeout=600
        )
        response.raise_for_status()
        result = response.json()
        
        if "response" not in result or not result["response"].strip():
            return jsonify({'error': 'Model returned no output'}), 500
        
        email_text = result["response"].strip()
        return jsonify({'email': email_text})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5000)
