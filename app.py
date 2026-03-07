import os
import tempfile
from flask import Flask, render_template, request, send_file, after_this_request
from pypdf import PdfReader, PdfWriter

app = Flask(__name__)

@app.route('/')
def index():
    """Renders the main upload page."""
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt():
    """Handles the PDF upload, encryption, and download."""
    
    # 1. Check if the post request has the file part
    if 'pdf_file' not in request.files:
        return "No file part provided", 400
    
    file = request.files['pdf_file']
    password = request.form.get('password')

    # 2. Check if the user selected a file
    if file.filename == '':
        return "No selected file", 400

    # 3. Validate that a file, a password were provided, and it's a PDF
    if file and file.filename.lower().endswith('.pdf') and password:
        
        # Create a temporary file path to store the encrypted PDF before sending
        temp_dir = tempfile.gettempdir()
        encrypted_filename = f"encrypted_{file.filename}"
        encrypted_path = os.path.join(temp_dir, encrypted_filename)

        try:
            # 4. Read the uploaded PDF file
            reader = PdfReader(file)
            writer = PdfWriter()

            # 5. Copy all pages from the original PDF to the new one
            for page in reader.pages:
                writer.add_page(page)

            # 6. Encrypt the new PDF with the user-provided password
            writer.encrypt(password)

            # 7. Save the encrypted file to the temporary path
            with open(encrypted_path, "wb") as f_out:
                writer.write(f_out)

            # 8. Set up a hook to automatically delete the file after it's sent to the user
            @after_this_request
            def cleanup(response):
                try:
                    os.remove(encrypted_path)
                except Exception as e:
                    print(f"Error removing temp file: {e}")
                return response

            # 9. Send the encrypted PDF back to the user as an attachment
            return send_file(
                encrypted_path,
                as_attachment=True,
                download_name=f"locked_{file.filename}"
            )
            
        except Exception as e:
            return f"An error occurred while encrypting: {str(e)}", 500
    else:
        return "Please upload a valid .pdf file and provide a password.", 400

if __name__ == '__main__':
    # Run the application
    app.run(debug=True)
