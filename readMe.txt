## 📂 Project Structure

This structure ensures "vendoring" (keeping libraries local) and separation of concerns.

```text
PII_Scanner/
├── .gitignore             # Prevents pushing 50MB of local libs to GitHub
├── README.txt             # Project documentation (this file)
└── src/
    ├── app.py             # Web server & request controller
    ├── detector.py        # Core PII logic & PDF/Word extraction
    ├── index.html         # Frontend user interface
    └── lib/               # Local Python libraries (pypdf, docx, etc.)

===========================================================
SAFE-SCRUB: INTERNAL PII SCANNER (BANKING VERSION)
===========================================================

1. OVERVIEW
Safe-Scrub is a "Local-First" security tool designed to identify 
Personally Identifiable Information (PII) within documents. 
Unlike cloud-based scanners, this tool processes everything 
on your local machine, ensuring no data leaves the bank's 
secure environment.

2. FILE DESCRIPTIONS
- app.py: 
  The "Brain" of the operation. It runs a local HTTP server 
  (Port 8080). It handles file uploads, manages the local 
  library paths (vendoring), and coordinates between the 
  Frontend and the Detection engine.

- detector.py: 
  The "Expert." Contains the PIIDetector class. It uses 
  advanced Regex, the Luhn Algorithm, and Metadata Filtering 
  to find Credit Cards, SWIFT codes, and Emails while 
  ignoring PDF technical noise and "garbage" binary data.

- index.html: 
  The "Face." A clean, mobile-responsive web interface that 
  allows users to drag-and-drop files, view a loading 
  spinner during processing, and see formatted scan results.

- .gitignore: 
  The "Gatekeeper." Specifically configured to ignore the 
  'src/lib' folder so that heavy third-party libraries 
  aren't uploaded to your version control (GitHub/GitLab).

3. KEY SECURITY FEATURES
- Luhn Validation: Validates credit cards mathematically.
- Entropy Filtering: Ignores binary noise and PDF font maps.
- Blacklist: Prevents false positives from PDF technical tags.
- Zero-Cloud: No external APIs; 100% air-gapped compatible.

4. REQUIREMENTS
- Python 3.x
- Third-party libraries stored in src/lib:
  * pypdf (for PDF extraction)
  * python-docx (for Word extraction)
===========================================================