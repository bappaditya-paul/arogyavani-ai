import sys
import json
import os
sys.stdout.reconfigure(encoding='utf-8')

from src.stt_engine import STTEngine
from src.detector import LanguageDetector
from src.cleaner import clean_medical_text
from src.triage import ClinicalTriage

def simulate_pipeline(text_input, label):
    """
    Simulates the Full Input Layer + Triage pipeline.
    """
    print(f"\n{'='*20}")
    print(f" TESTING: {label}")
    print(f"{'='*20}")
    print(f"Original: {text_input}")
    
    # 1. Detect Language
    detector = LanguageDetector()
    lang = detector.detect_language(text_input)
    print(f"Detected Language: {lang}")
    
    # 2. Clean Text
    cleaned = clean_medical_text(text_input)
    print(f"Cleaned Text: {cleaned}")
    
    # 3. Clinical Extraction & Triage (NVIDIA API)
    print("\n[AI Triage Processing...]")
    triage_system = ClinicalTriage()
    structured_data = triage_system.extract_and_triage(cleaned)
    
    print("\nStructured Clinical Output:")
    print(json.dumps(structured_data, indent=4, ensure_ascii=False))
    
    return structured_data

if __name__ == "__main__":
    # Test Case 1 (Mixed Hindi/English)
    simulate_pipeline("Pet me pain ho raha hai since 2 days", "Abdominal Pain (Mixed)")
    
    # Test Case 2 (Emergency - English)
    simulate_pipeline("I am having severe chest pain and cannot breathe", "Cardiac Emergency")
    
    # Test Case 3 (Bengali)
    simulate_pipeline("আমার খুব জ্বর হয়েছে", "Fever (Bengali)")

