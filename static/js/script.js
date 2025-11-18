// Compress PDF Tool - Frontend JavaScript

let currentFile = null;

// File upload handling
document.getElementById('pdfInput').addEventListener('change', handleFileSelect);

// Drag and drop functionality
const uploadArea = document.getElementById('uploadArea');
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('drop', handleDrop);
uploadArea.addEventListener('dragleave', handleDragLeave);

function handleDragOver(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#667eea';
    uploadArea.style.background = 'linear-gradient(135deg, #d4edda 0%, #c3e6cb 100%)';
}

function handleDragLeave(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#dee2e6';
    uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
}

function handleDrop(e) {
    e.preventDefault();
    e.stopPropagation();
    uploadArea.style.borderColor = '#dee2e6';
    uploadArea.style.background = 'linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)';
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
}

function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    if (!file.type.includes('pdf') && !file.name.toLowerCase().endsWith('.pdf')) {
        showError('Please select a valid PDF file.');
        return;
    }

    if (file.size > 50 * 1024 * 1024) {
        showError('File size exceeds 50MB limit.');
        return;
    }

    currentFile = file;
    
    // Show PDF info
    const fileSizeKB = (file.size / 1024).toFixed(2);
    const fileSizeMB = (file.size / (1024 * 1024)).toFixed(2);
    const sizeText = file.size > 1024 * 1024 ? `${fileSizeMB} MB` : `${fileSizeKB} KB`;
    
    document.getElementById('pdfInfoText').textContent = 
        `${file.name} • ${sizeText}`;
    
    document.getElementById('pdfInfo').classList.remove('d-none');
    document.getElementById('compressionOptions').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
}

function compressPDF() {
    if (!currentFile) {
        showError('Please upload a PDF file first.');
        return;
    }
    
    const compressionLevel = document.getElementById('compressionLevel').value;
    
    // Show loading
    document.getElementById('loadingSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    document.getElementById('compressBtn').disabled = true;
    
    const formData = new FormData();
    formData.append('file', currentFile);
    formData.append('compression_level', compressionLevel);
    
    fetch('/compress', {
        method: 'POST',
        body: formData
    })
    .then(async response => {
        const contentType = response.headers.get('content-type') || '';
        
        if (response.ok && contentType.includes('application/pdf')) {
            // PDF blob response
            const blob = await response.blob();
            
            // Verify blob is not empty
            if (blob.size === 0) {
                throw new Error('Downloaded file is empty');
            }
            
            // Get compression stats from headers
            const originalSize = parseInt(response.headers.get('X-Original-Size') || '0');
            const compressedSize = parseInt(response.headers.get('X-Compressed-Size') || '0');
            const compressionRatio = parseFloat(response.headers.get('X-Compression-Ratio') || '0');
            
            // Ensure blob has correct MIME type
            const pdfBlob = new Blob([blob], { type: 'application/pdf' });
            
            // Create download URL
            const url = window.URL.createObjectURL(pdfBlob);
            
            // Set download button
            const downloadBtn = document.getElementById('downloadBtn');
            downloadBtn.href = url;
            downloadBtn.download = currentFile.name.replace('.pdf', '') + '_compressed.pdf';
            
            // Download automatically
            const a = document.createElement('a');
            a.href = url;
            a.download = currentFile.name.replace('.pdf', '') + '_compressed.pdf';
            a.style.display = 'none';
            document.body.appendChild(a);
            a.click();
            
            // Clean up after a short delay
            setTimeout(() => {
                window.URL.revokeObjectURL(url);
                document.body.removeChild(a);
            }, 100);
            
            // Format file sizes
            const originalSizeKB = (originalSize / 1024).toFixed(2);
            const originalSizeMB = (originalSize / (1024 * 1024)).toFixed(2);
            const originalSizeText = originalSize > 1024 * 1024 ? `${originalSizeMB} MB` : `${originalSizeKB} KB`;
            
            const compressedSizeKB = (compressedSize / 1024).toFixed(2);
            const compressedSizeMB = (compressedSize / (1024 * 1024)).toFixed(2);
            const compressedSizeText = compressedSize > 1024 * 1024 ? `${compressedSizeMB} MB` : `${compressedSizeKB} KB`;
            
            // Show success with compression stats
            document.getElementById('loadingSection').classList.add('d-none');
            document.getElementById('resultSection').classList.remove('d-none');
            document.getElementById('resultInfo').textContent = 
                `PDF compressed successfully! Original: ${originalSizeText} → Compressed: ${compressedSizeText} (${compressionRatio.toFixed(1)}% reduction)`;
            document.getElementById('compressBtn').disabled = false;
            
        } else {
            // Error response
            const data = await response.json();
            throw new Error(data.error || 'Failed to compress PDF');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        showError(error.message || 'Failed to compress PDF. Please try again.');
        document.getElementById('loadingSection').classList.add('d-none');
        document.getElementById('compressBtn').disabled = false;
    });
}

function resetCompressor() {
    currentFile = null;
    
    // Hide sections
    document.getElementById('pdfInfo').classList.add('d-none');
    document.getElementById('compressionOptions').classList.add('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('errorSection').classList.add('d-none');
    document.getElementById('loadingSection').classList.add('d-none');
    
    // Reset form
    document.getElementById('pdfInput').value = '';
    document.getElementById('compressionLevel').value = 'medium';
    
    document.getElementById('compressBtn').disabled = false;
}

function showError(message) {
    document.getElementById('errorText').textContent = message;
    document.getElementById('errorSection').classList.remove('d-none');
    document.getElementById('resultSection').classList.add('d-none');
    document.getElementById('loadingSection').classList.add('d-none');
}



