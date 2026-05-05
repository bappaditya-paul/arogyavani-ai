import os
import json
from openai import OpenAI

# ---------------------------------------------------------
# PASTE YOUR NVIDIA API KEY HERE OR IN A .env FILE
# ---------------------------------------------------------
NVIDIA_API_KEY = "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"
# ---------------------------------------------------------

class ClinicalTriage:
    def __init__(self):
        self.client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=NVIDIA_API_KEY
        )
        self.model = "meta/llama-3.1-70b-instruct" # Standard clinical extraction model

    def extract_and_triage(self, text):
        """
        Calls NVIDIA API to convert raw patient text into structured medical JSON.
        """
        system_prompt = """
        You are a clinical information extraction and triage system.
        
        TASK:
        Convert the patient text into structured medical JSON.
        
        STRICT RULES:
        * Output ONLY valid JSON.
        * No explanations or markdown.
        * Normalize to clinical terms.
        
        NORMALIZATION:
        * "pet me pain" -> "abdominal pain"
        * "bukhar" -> "fever"
        * "saans nahi aa rahi" -> "breathing difficulty"
        * "chest pain" -> High Severity
        * "unconscious" -> EMERGENCY
        
        TRIAGE RULES:
        * chest pain, breathing difficulty, unconscious -> "emergency"
        * severe pain + >2 days -> "urgent"
        * mild symptoms -> "low"
        
        JSON SCHEMA:
        {
            "symptoms": [],
            "duration": "",
            "severity": "low | medium | high",
            "possible_condition": "",
            "specialty_needed": "",
            "triage_level": "low | urgent | emergency"
        }
        """

        try:
            completion = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": text}
                ],
                temperature=0.1,
                top_p=0.7,
                max_tokens=1024
            )
            
            response_content = completion.choices[0].message.content
            return json.loads(response_content)
        
        except Exception as e:
            return {
                "error": f"Failed to connect to NVIDIA API: {str(e)}",
                "symptoms": [],
                "triage_level": "low"
            }

if __name__ == "__main__":
    # Test stub
    triage = ClinicalTriage()
    sample_text = "Pet me pain ho raha hai since 2 days"
    result = triage.extract_and_triage(sample_text)
    print(json.dumps(result, indent=4))
