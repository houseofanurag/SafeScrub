import sys
import os
import http.server
import socketserver
import json
import cgi

# --- 1. SETUP LOCAL LIBRARY PATH (Vendoring) ---
# Ensures pypdf and python-docx are found in src/lib
base_dir = os.path.dirname(os.path.abspath(__file__))
lib_path = os.path.join(base_dir, 'lib')

if lib_path not in sys.path:
    sys.path.insert(0, lib_path)

# --- 2. FLEXIBLE INTERNAL IMPORT ---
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
        
        html_path = os.path.join(base_dir, "index.html")
        try:
            with open(html_path, "rb") as f:
                self.wfile.write(f.read())
        except FileNotFoundError:
            self.wfile.write(b"Error: index.html not found.")

    def do_POST(self):
        """Handle file uploads for Text, PDF, and Word docs"""
        results = []
        filename = "Unknown"
        try:
            # Parse the multipart form data
            form = cgi.FieldStorage(
                fp=self.rfile,
                headers=self.headers,
                environ={'REQUEST_METHOD': 'POST'}
            )
            
            if 'file' in form:
                file_item = form['file']
                filename = file_item.filename
                raw_data = file_item.file.read()

                # Initialize detector and process
                detector = PIIDetector()
                
                # Extract text using the logic now inside detector.py
                content = detector.extract_text(raw_data, filename)
                
                # Run the Regex detection logic
                results = detector.detect(content)

        except Exception as e:
            # Log technical details to terminal for debugging
            print(f"--- Technical Log: {type(e).__name__} ---")
            print(f"Details: {str(e)}")
            
            results = [{
                "type": "SYSTEM_NOTICE",
                "value": "Scan Failed",
                "context": f"Error processing {filename}: {str(e)}"
            }]

        # Send JSON response back to the frontend
        self.send_response(200)
        self.send_header("Content-type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(results).encode())

if __name__ == "__main__":
    # Allow restarting the server immediately without 'Address already in use' errors
    socketserver.TCPServer.allow_reuse_address = True
    
    with socketserver.TCPServer(("127.0.0.1", PORT), PIIHandler) as httpd:
        print(f"✅ Success! Local PII Scanner is active.")
        print(f"👉 Supporting: .txt, .pdf, .docx, .csv, .json")
        print(f"🔗 URL: http://127.0.0.1:{PORT}")
        httpd.serve_forever()