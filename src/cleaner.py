import re

def clean_medical_text(text):
    """
    Cleans medical transcription text by removing fillers and noise.
    """
    if not text:
        return ""

    # Comprehensive list of common fillers in English, Hindi, and Bengali
    fillers = [
        # English
        r'\bumm+\b', r'\berr+\b', r'\buhh+\b', r'\bah+\b', r'\blike\b', r'\byou know\b',
        # Bengali
        r'\bমানে\b', r'\bআর কি\b', r'\bএকচুয়ালি\b', r'\bঐ\b',
        # Hindi
        r'\bमतलब\b', r'\bअह\b', r'\bहम्म\b', r'\bवो\b'
    ]
    
    cleaned = text
    for filler in fillers:
        cleaned = re.sub(filler, '', cleaned, flags=re.IGNORECASE)
    
    # Remove noise artifacts — keep Devanagari (U+0900–U+097F), Bengali (U+0980–U+09FF),
    # Latin alphanumeric, spaces, and key medical punctuation (? . ।)
    cleaned = re.sub(r'[^\w\s\?\.।\u0900-\u09FF]', '', cleaned)
    
    # Language specific punctuation: । (Bengali/Hindi full stop)
    
    # Remove extra spaces
    cleaned = re.sub(r'\s+', ' ', cleaned).strip()
    
    # Handle casing (standardize to sentence case for English)
    if cleaned and cleaned[0].islower():
        cleaned = cleaned[0].upper() + cleaned[1:]
        
    return cleaned