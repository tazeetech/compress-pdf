# Compress PDF Tool

A modern, responsive Flask-based web application for compressing PDF files to reduce file size. This tool allows users to compress PDF documents while maintaining quality using different compression levels.

## Features

- **Reduce PDF File Size**: Compress PDF files with three compression levels (Low, Medium, High)
- **Quality Preservation**: Choose compression level based on your quality requirements
- **Modern UI**: Responsive design matching the image-to-JPG converter tool appearance
- **Drag & Drop Support**: Easy file upload with drag and drop functionality
- **Compression Stats**: View original size, compressed size, and compression ratio
- **Instant Download**: Download compressed PDF files immediately after processing

## Requirements

- Python 3.7 or higher
- Flask 3.0.0 or higher
- PyMuPDF 1.23.8 or higher
- Werkzeug 3.0.1 or higher

## Installation

1. Install the required dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the Flask application:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

3. Upload a PDF file
4. Select compression level (Low, Medium, or High)
5. Click "Compress PDF" to reduce file size
6. Download the compressed PDF file

## Compression Levels

- **Low**: Best quality preservation, minimal size reduction
- **Medium**: Balanced compression (Recommended)
- **High**: Maximum compression, smaller file size (may slightly reduce quality)

## API Endpoints

### `GET /`
Renders the main application page.

### `POST /compress`
Compresses a PDF file.

**Request:**
- Method: POST
- Content-Type: multipart/form-data
- Parameters:
  - `file`: PDF file (required)
  - `compression_level`: Compression level - 'low', 'medium', or 'high' (optional, default: 'medium')

**Response:**
- Success: PDF file download with compression stats in headers
- Error: JSON with error message

**Response Headers:**
- `X-Original-Size`: Original file size in bytes
- `X-Compressed-Size`: Compressed file size in bytes
- `X-Compression-Ratio`: Compression ratio percentage

### `GET /health`
Health check endpoint.

**Response:**
```json
{
  "status": "OK",
  "service": "Compress PDF Tool",
  "pdf_library_available": true,
  "timestamp": "2024-01-01T00:00:00.000000"
}
```

### `GET /info`
Service information endpoint.

**Response:**
```json
{
  "service": "Compress PDF Tool",
  "version": "1.0.0",
  "supported_formats": ["pdf"],
  "max_file_size_mb": 50,
  "pdf_library_available": true,
  "endpoints": {
    "compress": "POST /compress - Compress PDF file",
    "health": "GET /health - Health check",
    "info": "GET /info - Service information"
  }
}
```

## Configuration

- Maximum file size: 50MB (configurable in `app.py`)
- Upload folder: `uploads/` (created automatically)
- Output folder: `outputs/` (created automatically)

## Security Notes

- All uploaded files are automatically deleted after processing
- Files are processed in temporary locations and cleaned up immediately
- The tool preserves PDF structure and content while reducing file size

## Troubleshooting

### Error: "PDF library not available"
- Install PyMuPDF: `pip install PyMuPDF`

### Error: "File too large"
- Maximum file size is 50MB
- Compress the PDF file or split it into smaller files

### PermissionError on Windows
- The reloader is automatically disabled on Windows to avoid conflicts
- This is normal and the application will work correctly

## License

This project is part of the Toolverse suite of online tools.



