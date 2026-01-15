import os
import uuid
from flask import Flask, request, jsonify, render_template, send_from_directory
import pytesseract
from pdf2image import convert_from_path
import fitz  # PyMuPDF
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = '/uploads'
OUTPUT_FOLDER = '/outputs'
ALLOWED_EXTENSIONS = {'pdf'}

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    files = request.files.getlist('files')
    file_paths = []
    for f in files:
        if f and allowed_file(f.filename):
            filename = secure_filename(f.filename)
            unique_name = str(uuid.uuid4()) + '.pdf'
            path = os.path.join(app.config['UPLOAD_FOLDER'], unique_name)
            f.save(path)
            file_paths.append((filename, path))
    return jsonify({'filenames': [x[0] for x in file_paths], 'paths': [x[1] for x in file_paths]})

@app.route('/process', methods=['POST'])
def process_files():
    data = request.json
    paths = data.get('paths', [])
    results = []

    for original_path in paths:
        try:
            # Convert each page to image
            pages = convert_from_path(original_path, dpi=300)

            # Create new PDF with OCR text overlay
            doc = fitz.open()
            for page_image in pages:
                # OCR
                ocr_text = pytesseract.image_to_pdf_or_hocr(page_image, extension='hocr')
                img_bytes = page_image.tobytes("JPEG")
                
                # Add blank page
                rect = fitz.Rect(0, 0, page_image.width * 0.75, page_image.height * 0.75)  # adjust scale
                page = doc.new_page(width=rect.width, height=rect.height)
                
                # Insert image as background
                page.insert_image(rect, stream=img_bytes)

                # Insert invisible text layer
                page.insert_htmlbox(rect, str(ocr_text.decode()), fontsize=0)

            output_path = os.path.join(app.config['OUTPUT_FOLDER'], os.path.basename(original_path))
            doc.save(output_path)
            doc.close()

            results.append({
                'original': os.path.basename(original_path),
                'output': os.path.basename(output_path),
                'status': 'success'
            })
        except Exception as e:
            results.append({
                'original': os.path.basename(original_path),
                'output': None,
                'status': 'failed',
                'error': str(e)
            })

    return jsonify(results)

@app.route('/download/<filename>')
def download_file(filename):
    return send_from_directory(app.config['OUTPUT_FOLDER'], filename, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
