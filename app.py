"""
Compress PDF Tool - Flask Backend
Compresses PDF files to reduce file size using PyMuPDF
"""

import os
import logging
import tempfile
from flask import Flask, request, jsonify, render_template, Response
from werkzeug.utils import secure_filename
from datetime import datetime

try:
    import fitz  # PyMuPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Configuration
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)


def allowed_file(filename):
    """Check if the uploaded file has an allowed extension."""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def compress_pdf(input_path, output_path, compression_level='medium'):
    """
    Compress a PDF file.
    
    Args:
        input_path: Path to input PDF
        output_path: Path to save compressed PDF
        compression_level: 'low', 'medium', or 'high'
    
    Returns:
        (success, error_message, original_size, compressed_size)
    """
    try:
        logger.info(f"Compressing PDF: {input_path} with level: {compression_level}")
        
        # Get original file size
        original_size = os.path.getsize(input_path)
        
        # Open the PDF
        pdf_doc = fitz.open(input_path)
        
        # Set compression parameters based on level
        if compression_level == 'high':
            # Maximum compression - may reduce quality
            garbage = 4
            deflate = True
            clean = True
            ascii = False
        elif compression_level == 'low':
            # Minimal compression - preserves quality
            garbage = 1
            deflate = False
            clean = False
            ascii = False
        else:  # medium
            # Balanced compression
            garbage = 2
            deflate = True
            clean = True
            ascii = False
        
        # Save with compression
        pdf_doc.save(
            output_path,
            garbage=garbage,
            deflate=deflate,
            clean=clean,
            ascii=ascii,
            incremental=False,
            encryption=fitz.PDF_ENCRYPT_NONE
        )
        
        pdf_doc.close()
        
        # Verify the compressed PDF
        verify_doc = fitz.open(output_path)
        if len(verify_doc) == 0:
            verify_doc.close()
            if os.path.exists(output_path):
                os.remove(output_path)
            return False, "Failed to compress PDF. The output file is invalid.", original_size, 0
        
        verify_doc.close()
        
        # Get compressed file size
        compressed_size = os.path.getsize(output_path)
        
        logger.info(f"PDF compressed successfully: {original_size} bytes -> {compressed_size} bytes")
        return True, None, original_size, compressed_size
        
    except Exception as e:
        logger.error(f"Error compressing PDF: {str(e)}")
        return False, f"Error compressing PDF: {str(e)}", 0, 0


@app.route('/', methods=['GET'])
def home():
    return render_template('index.html')


@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'OK',
        'service': 'Compress PDF Tool',
        'pdf_library_available': PDF_AVAILABLE,
        'timestamp': datetime.utcnow().isoformat()
    })


@app.route('/info', methods=['GET'])
def info():
    return jsonify({
        'service': 'Compress PDF Tool',
        'version': '1.0.0',
        'supported_formats': list(ALLOWED_EXTENSIONS),
        'max_file_size_mb': app.config['MAX_CONTENT_LENGTH'] // (1024 * 1024),
        'pdf_library_available': PDF_AVAILABLE,
        'endpoints': {
            'compress': 'POST /compress - Compress PDF file',
            'health': 'GET /health - Health check',
            'info': 'GET /info - Service information'
        }
    })


@app.route('/compress', methods=['POST'])
def compress_file():
    """Compress PDF file."""
    try:
        if 'file' not in request.files:
            logger.warning("No file uploaded")
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            logger.warning("No file selected")
            return jsonify({'error': 'No file selected'}), 400

        if not allowed_file(file.filename):
            logger.warning(f"Invalid file type: {file.filename}")
            return jsonify({'error': 'Invalid file type. Only .pdf files are allowed.'}), 400

        if not PDF_AVAILABLE:
            return jsonify({'error': 'PDF library not available. Please install PyMuPDF.'}), 500

        # Get compression level
        compression_level = request.form.get('compression_level', 'medium')
        if compression_level not in ['low', 'medium', 'high']:
            compression_level = 'medium'

        filename = secure_filename(file.filename)
        unique_id = str(os.urandom(8).hex())[:8]
        filename = f"{unique_id}_{filename}"

        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)
        logger.info(f"File uploaded to {upload_path}")

        # Create output filename
        base_name = os.path.splitext(os.path.basename(file.filename))[0]
        output_filename = f"{base_name}_compressed.pdf"
        output_path = os.path.join(app.config['OUTPUT_FOLDER'], f"{unique_id}_{output_filename}")

        try:
            # Compress the PDF
            success, error_msg, original_size, compressed_size = compress_pdf(
                upload_path, 
                output_path, 
                compression_level
            )

            if success:
                # Verify file exists and is readable
                if not os.path.exists(output_path):
                    return jsonify({'error': 'Output file not found'}), 500
                    
                file_size = os.path.getsize(output_path)
                if file_size == 0:
                    return jsonify({'error': 'Output file is empty'}), 500

                # Verify PDF is valid before sending
                try:
                    verify_doc = fitz.open(output_path)
                    if len(verify_doc) == 0:
                        verify_doc.close()
                        os.remove(output_path)
                        return jsonify({'error': 'PDF file is invalid'}), 500
                    verify_doc.close()
                except Exception as e:
                    logger.error(f"PDF validation failed: {str(e)}")
                    if os.path.exists(output_path):
                        os.remove(output_path)
                    return jsonify({'error': 'PDF file is corrupted'}), 500

                # Read file as binary and send it
                try:
                    with open(output_path, 'rb') as f:
                        file_data = f.read()

                    # Verify we read the correct amount
                    if len(file_data) != file_size:
                        return jsonify({'error': 'File read error'}), 500

                    # Verify PDF header
                    if not file_data.startswith(b'%PDF'):
                        return jsonify({'error': 'Invalid PDF file format'}), 500

                    # Calculate compression ratio
                    compression_ratio = ((original_size - compressed_size) / original_size * 100) if original_size > 0 else 0

                    response = Response(
                        file_data,
                        mimetype='application/pdf',
                        headers={
                            'Content-Disposition': f'attachment; filename="{output_filename}"',
                            'Content-Length': str(file_size),
                            'Content-Type': 'application/pdf',
                            'X-Original-Size': str(original_size),
                            'X-Compressed-Size': str(compressed_size),
                            'X-Compression-Ratio': f'{compression_ratio:.1f}'
                        }
                    )
                    
                    # Clean up after sending
                    try:
                        if os.path.exists(output_path):
                            os.remove(output_path)
                    except Exception as e:
                        logger.warning(f"Failed to clean up output file: {str(e)}")
                    
                    return response
                except Exception as e:
                    logger.error(f"Error reading file: {str(e)}")
                    if os.path.exists(output_path):
                        os.remove(output_path)
                    return jsonify({'error': 'Failed to read output file'}), 500
            else:
                logger.error(f"Compression failed: {error_msg}")
                return jsonify({'error': error_msg}), 400

        finally:
            # Cleanup upload file
            try:
                if os.path.exists(upload_path):
                    os.remove(upload_path)
            except Exception as e:
                logger.error(f"Cleanup upload error: {str(e)}")

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': 'An unexpected error occurred. Please try again.'}), 500


@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 50MB.'}), 413


@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(e):
    logger.error(f"Internal server error: {str(e)}")
    return jsonify({'error': 'Internal server error. Please try again.'}), 500


if __name__ == '__main__':
    logger.info("Starting Compress PDF Tool service")
    if not PDF_AVAILABLE:
        logger.warning("PyMuPDF not available. Please install it: pip install PyMuPDF")
    port = int(os.environ.get('PORT', 5000))
    # Disable reloader on Windows to avoid conflicts
    use_reloader = False if os.name == 'nt' else True
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=use_reloader)



