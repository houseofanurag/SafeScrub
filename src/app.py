import http.server
import socketserver
import json
import cgi
import os
import sys

# Add current directory to path for detector import
sys.path.append(os.path.dirname(__file__))

try:
    from detector import PIIDetector
except ImportError:
    from src.detector import PIIDetector

PORT = 8080

class PIIHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        """Serve the frontend interface"""
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        
        base_path = os.path.dirname(__file__)
        html_path = os.path.join(base_path, "index.html")
        
        try:
            with open(html_path, "rb") as f:
                self.wfile.write(f.read())
        except FileNotFoundError:
            self.wfile.write(b"Error: index.html not found.")

    def do_POST(self):
        """Handle file uploads and prevent binary decoding crashes"""
        results = []
        try:
            # We wrap the FieldStorage initialization. 
            # If a PDF contains bytes that break UTF-8, this block catches it.
            form = cgi.FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={'REQUEST_METHOD': 'POST'}
            )
            
            if 'file' in form:
                file_item = form['file']
                filename = file_item.filename
                
                # Check extension BEFORE trying to read/decode
                if filename.lower().endswith(('.pdf', '.png', '.jpg', '.zip', '.exe')):
                    results = [{
                        "type": "FILE_LIMITATION",
                        "value": filename,
                        "context": "PDF/Binary detected. Native scanning requires 'pypdf' library."
                    }]
                else:
                    raw_data = file_item.file.read()
                    try:
                        content = raw_data.decode('utf-8')
                    except UnicodeDecodeError:
                        content = raw_data.decode('latin-1', errors='replace')

                    detector = PIIDetector()
                    results = detector.detect(content)

        except Exception as e:
            # This consumes 'e' to avoid the 'unused variable' warning 
            # and logs the specific error to your Eclipse console.
            print(f"--- Technical Log: {type(e).__name__} ---")
            print(f"Details: {str(e)}")
            
            results = [{
                "type": "SYSTEM_NOTICE",
                "value": "Binary File Detected",
                "context": "The scanner cannot process binary bytes (like those in PDFs) as text."
            }]

        # Send JSON response
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(results).encode())

if __name__ == "__main__":
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("127.0.0.1", PORT), PIIHandler) as httpd:
        print(f"✅ Success! Banking PII Scanner is running.")
        print(f"👉 Open browser to: http://127.0.0.1:{PORT}")
        httpd.serve_forever()