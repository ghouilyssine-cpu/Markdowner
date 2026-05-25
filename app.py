from flask import Flask, render_template, request, jsonify
from markdown_classifier import MarkdownClassifier
import os
from pypdf import PdfReader
import io

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/extract', methods=['POST'])
def extract_text():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400
    
    if file:
        filename = file.filename.lower()
        if filename.endswith('.pdf'):
            try:
                reader = PdfReader(io.BytesIO(file.read()))
                text = ""
                for page in reader.pages:
                    text += page.extract_text() + "\n"
                return jsonify({'text': text})
            except Exception as e:
                return jsonify({'error': f'Failed to parse PDF: {str(e)}'}), 500
        elif filename.endswith('.txt'):
            try:
                text = file.read().decode('utf-8')
                return jsonify({'text': text})
            except Exception as e:
                return jsonify({'error': f'Failed to read text file: {str(e)}'}), 500
        else:
            return jsonify({'error': 'Unsupported file type. Use PDF or TXT.'}), 400

@app.route('/api/classify', methods=['POST'])
def classify():
    data = request.json
    raw_text = data.get('raw', '')
    markdown_text = data.get('markdown', '')
    
    classifier = MarkdownClassifier(raw_text, markdown_text)
    result = classifier.classify()
    
    return jsonify(result)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
