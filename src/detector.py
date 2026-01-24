import re

class PIIDetector:
    def __init__(self):
        # Specific banking patterns
        self.registry = {
            "Credit Card": r"\b(?:\d[ -]*?){13,16}\b",
            "Email Address": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
            "Swift/BIC Code": r"\b[A-Z]{6}[A-Z0-9]{2}([A-Z0-9]{3})?\b",
            "SSN/National ID": r"\b\d{3}-\d{2}-\d{4}\b"
        }

    def detect(self, text):
        findings = []
        for pii_type, pattern in self.registry.items():
            for match in re.finditer(pattern, text):
                findings.append({
                    "type": pii_type,
                    "value": match.group(),  # In a real bank tool, maybe only store the first/last 4
                    "start": match.start(),
                    "end": match.end(),
                    "context": text[max(0, match.start()-20) : min(len(text), match.end()+20)]
                })
        return findings

# Quick Test logic
if __name__ == "__main__":
    scanner = PIIDetector()
    test_data = "Transaction confirmed for user@email.com with Swift code ABCDEF12."
    results = scanner.detect(test_data)
    
    for issue in results:
        print(f"FOUND: {issue['type']} at position {issue['start']}")