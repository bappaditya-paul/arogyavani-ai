from langdetect import detect, detect_langs

class LanguageDetector:
    def __init__(self):
        # Supported languages: Bengali (bn), Hindi (hi), English (en)
        self.supported_langs = ['bn', 'hi', 'en']

    def detect_language(self, text):
        """
        Detects the primary language of the text.
        Returns the ISO code or 'mixed' if multiple languages are present.
        """
        if not text.strip():
            return "unknown"

        try:
            # Get probabilities
            langs = detect_langs(text)
            
            # Simple logic for mixed language (if top 2 are close)
            if len(langs) > 1:
                if langs[0].prob < 0.7:
                    return "mixed"
            
            detected = langs[0].lang
            return detected if detected in self.supported_langs else "other"
        except Exception as e:
            return f"detection_error: {e}"

if __name__ == "__main__":
    detector = LanguageDetector()
    print(f"Test Bengali: {detector.detect_language('আমার নাম')}")
    print(f"Test Hindi: {detector.detect_language('मेरा नाम')}")
    print(f"Test English: {detector.detect_language('My name')}")
    print(f"Test Mixed: {detector.detect_language('My name is Bappa and আমি ভালো আছি')}")
