import torch
from transformers import pipeline
import librosa
import os

class STTEngine:
    def __init__(self, model_id="ai4bharat/indicconformer_stt_hi_hybrid_ctc_rnnt_large"):
        """
        Initializes the IndicConformer pipeline.
        Defaulting to Hindi for initialization, but can be switched.
        """
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.model_id = model_id
        try:
            self.asr_pipeline = pipeline(
                "automatic-speech-recognition",
                model=self.model_id,
                device=0 if self.device == "cuda" else -1
            )
        except Exception as e:
            print(f"Error initializing STT Pipeline: {e}")
            self.asr_pipeline = None

    def transcribe(self, audio_path):
        """
        Transcribes audio from a given path.
        Handles format conversion and resampling to 16kHz.
        """
        if not self.asr_pipeline:
            return "Error: STT Pipeline not initialized."

        if not os.path.exists(audio_path):
            return "Error: Audio file not found."

        try:
            # Load and resample audio to 16kHz
            audio, rate = librosa.load(audio_path, sr=16000)
            
            # Run inference
            result = self.asr_pipeline(audio)
            return result.get("text", "")
        except Exception as e:
            return f"Error during transcription: {e}"

if __name__ == "__main__":
    # Test stub
    engine = STTEngine()
    print("STT Engine Loaded.")
