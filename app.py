from flask import Flask, render_template, request, jsonify, send_file
import os
import pandas as pd
from werkzeug.utils import secure_filename
import tempfile
import csv
from io import StringIO
from validators.placement_validator import PlacementValidator
from validators.claim_validator import ClaimValidator

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_PLACEMENT_EXTENSIONS = {'csv', 'xlsx'}
ALLOWED_CLAIM_EXTENSIONS = {'txt', 'edi'}

def allowed_file(filename, allowed_extensions):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in allowed_extensions

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/validate_placement', methods=['POST'])
def validate_placement():
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename, ALLOWED_PLACEMENT_EXTENSIONS):
        return jsonify({'error': 'Invalid file type. Please upload .csv or .xlsx files only.'}), 400
    
    try:
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Validate the file
        validator = PlacementValidator()
        errors = validator.validate_file(filepath)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        if errors:
            return jsonify({
                'success': False,
                'errors': errors,
                'error_count': len(errors)
            })
        else:
            return jsonify({
                'success': True,
                'message': 'Placement file validation successful! No errors found.'
            })
            
    except Exception as e:
        # Clean up file if it exists
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/validate_claim', methods=['POST'])
def validate_claim():
    if 'file' not in request.files:
        return jsonify({'error': 'No file selected'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if not allowed_file(file.filename, ALLOWED_CLAIM_EXTENSIONS):
        return jsonify({'error': 'Invalid file type. Please upload .txt or .edi files only.'}), 400
    
    try:
        # Save uploaded file temporarily
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Validate the file
        validator = ClaimValidator()
        errors = validator.validate_file(filepath)
        
        # Clean up uploaded file
        os.remove(filepath)
        
        if errors:
            return jsonify({
                'success': False,
                'errors': errors,
                'error_count': len(errors)
            })
        else:
            return jsonify({
                'success': True,
                'message': 'Claim file validation successful! No errors found.'
            })
            
    except Exception as e:
        # Clean up file if it exists
        if 'filepath' in locals() and os.path.exists(filepath):
            os.remove(filepath)
        return jsonify({'error': f'Error processing file: {str(e)}'}), 500

@app.route('/download_errors', methods=['POST'])
def download_errors():
    try:
        errors = request.json.get('errors', [])
        
        if not errors:
            return jsonify({'error': 'No errors to download'}), 400
        
        # Create CSV content
        output = StringIO()
        writer = csv.writer(output)
        writer.writerow(['Row/Line Number', 'Field/Segment', 'Error Message'])
        
        for error in errors:
            writer.writerow([error['row'], error['field'], error['message']])
        
        # Create temporary file
        temp_file = tempfile.NamedTemporaryFile(mode='w+', delete=False, suffix='.csv')
        temp_file.write(output.getvalue())
        temp_file.close()
        
        return send_file(temp_file.name, as_attachment=True, download_name='validation_errors.csv')
        
    except Exception as e:
        return jsonify({'error': f'Error generating CSV: {str(e)}'}), 500

if __name__ == '__main__':
    app.run(debug=True)
