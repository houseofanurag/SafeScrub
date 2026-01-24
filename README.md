# SafeScrub: Local-First PII Detection Engine

**SafeScrub** is a lightweight, privacy-focused tool designed to detect Personally Identifiable Information (PII) within various data formats. Built with high-security environments (like banking and healthcare) in mind, it ensures that sensitive data **never leaves your local machine.**

## 🛡️ Key Features

* **Zero-Cloud Dependency:** No data is sent to external APIs or cloud providers. All processing happens in RAM on your Mac.
* **Multi-Format Support:** Detects PII in Plain Text, JSON, CSV, and Logs.
* **Binary Safety:** Built-in protection against server crashes when encountering binary files (PDFs, Images).
* **Mobile-Responsive UI:** A clean, browser-based dashboard for easy scanning from any local device.
* **Audit-Ready:** Hashed output and local logging capabilities for compliance tracking.

## 🚀 Getting Started

### Prerequisites

* Python 3.10 or higher
* No external libraries required (Standard Library only)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-username/SafeScrub.git
cd SafeScrub

```

2. Run the local server:
```bash
python3 src/app.py

```


3. Open your browser and navigate to:
`http://127.0.0.1:8080`

## 🔍 How it Works

SafeScrub uses a modular **Detection Engine** that applies optimized Regular Expressions (Regex) to scan for:

* **Financial:** Credit Card Numbers, SWIFT/BIC Codes, IBANs.
* **Contact:** Email Addresses, Phone Numbers.
* **Identity:** SSNs, National IDs, Employee IDs.

The architecture uses a **Local Bridge** pattern via Python's `http.server` to provide a modern web interface without exposing data to the public internet.

## 🛠️ Project Structure

```text
SafeScrub/
├── src/
│   ├── app.py           # Local HTTP Server & Request Handler
│   ├── detector.py      # Regex Detection Logic
│   └── index.html       # Mobile-responsive Frontend
├── .gitignore           # Ensures local test data is never uploaded
└── README.md            # You are here!

```

## ⚖️ Disclaimer

*This project is a Proof of Concept (PoC). While it detects common PII patterns, it should be used as a supplementary tool alongside official corporate data loss prevention (DLP) strategies.*

## 📄 License

This project is licensed under the **MIT License** - see the LICENSE file for details.