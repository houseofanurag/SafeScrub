import re
import io
import string

try:
    from pypdf import PdfReader
    from docx import Document
except ImportError:
    PdfReader = None
    Document = None

class PIIDetector:
    def __init__(self):
        self.registry = {
            "Credit Card": r"\b(?:\d[ -]*?){13,16}\b",
            "Email Address": r"\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b",
            "Swift/BIC Code": r"\b[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?\b",
            "SSN/National ID": r"\b\d{3}-\d{2}-\d{4}\b"
        }
        self.blacklist = ["fontbbox", "italicangle", "obj", "xref", "f", "n", "/w [", "tounicode", "creationdate"]

    def luhn_check(self, card_number):
        digits = [int(d) for d in re.sub(r'\D', '', card_number)]
        if len(digits) < 13: return False
        checksum = 0
        for i, digit in enumerate(reversed(digits)):
            if i % 2 == 1:
                double = digit * 2
                checksum += double if double < 10 else double - 9
            else:
                checksum += digit
        return checksum % 10 == 0

    def is_garbage(self, context):
        """Checks if the context contains binary/non-printable 'garbage' characters"""
        # Count non-ASCII/non-printable characters
        printable = set(string.printable)
        non_printable_count = sum(1 for char in context if char not in printable)
        # If more than 10% of the context is gibberish, it's a binary stream/noise
        return (non_printable_count / len(context)) > 0.10

    def is_valid_finding(self, pii_type, value, context):
        ctx_low = context.lower()
        
        # 1. Block known PDF technical metadata and binary noise
        if any(word in ctx_low for word in self.blacklist): return False
        if self.is_garbage(context): return False

        # 2. Credit Card Validation
        if pii_type == "Credit Card":
            clean_val = re.sub(r'\D', '', value)
            if len(set(clean_val)) <= 1: return False # Ignore 0000...
            if not self.luhn_check(value): return False
            
            # Density Check
            digit_count = sum(c.isdigit() for c in context)
            if digit_count / len(context) > 0.60: return False

        # 3. Email Validation (Ignore short/broken strings like Z@ZF.X)
        if pii_type == "Email Address":
            if len(value) < 5 or "." not in value.split("@")[-1]: return False

        # 4. SWIFT Validation (Must be uppercase and surrounded by clean text)
        if pii_type == "Swift/BIC Code":
            if not value.isupper(): return False

        return True

    def extract_text(self, raw_data, filename):
        extension = filename.lower().split('.')[-1]
        text = ""
        try:
            if extension == 'pdf' and PdfReader:
                reader = PdfReader(io.BytesIO(raw_data))
                for page in reader.pages:
                    # Clean the extracted text of null bytes immediately
                    extracted = page.extract_text() or ""
                    text += extracted.replace('\x00', '') + "\n"
            elif extension == 'docx' and Document:
                doc = Document(io.BytesIO(raw_data))
                text = "\n".join([p.text for p in doc.paragraphs])
            else:
                try: text = raw_data.decode('utf-8')
                except: text = raw_data.decode('latin-1', errors='replace')
        except Exception as e:
            print(f"Error: {e}")
        return text

    def detect(self, text):
        findings = []
        for pii_type, pattern in self.registry.items():
            for match in re.finditer(pattern, text):
                val = match.group()
                # Window for checking binary noise
                context = text[max(0, match.start()-40) : min(len(text), match.end()+40)]
                
                if self.is_valid_finding(pii_type, val, context):
                    findings.append({
                        "type": pii_type,
                        "value": val,
                        "context": context.replace('\n', ' ').strip()
                    })
        return findings