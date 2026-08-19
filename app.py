from flask import Flask, render_template, request, send_file, jsonify
from PyPDF2 import PdfMerger
import os
from werkzeug.utils import secure_filename
import uuid

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/merge', methods=['POST'])
def merge_pdfs():
    if 'files[]' not in request.files:
        return jsonify({'error': 'No files uploaded'}), 400

    files = request.files.getlist('files[]')

    if len(files) < 2:
        return jsonify({'error': 'Please upload at least 2 PDF files'}), 400

    uploaded_files = []

    for file in files:
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            uploaded_files.append(filepath)
        else:
            return jsonify({'error': f'Invalid file: {file.filename}. Only PDF files are allowed.'}), 400

    try:
        merger = PdfMerger()

        for pdf in uploaded_files:
            merger.append(pdf)

        output_filename = f"merged_{uuid.uuid4()}.pdf"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

        merger.write(output_path)
        merger.close()

        for file in uploaded_files:
            os.remove(file)

        return send_file(output_path, as_attachment=True, download_name='merged.pdf')

    except Exception as e:
        for file in uploaded_files:
            if os.path.exists(file):
                os.remove(file)
        return jsonify({'error': f'Error merging PDFs: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
