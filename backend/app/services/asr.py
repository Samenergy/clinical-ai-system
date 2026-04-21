import speech_recognition as sr
from typing import Optional
from app.core.config import settings

class ASRService:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.language = settings.ASR_LANGUAGE
    
    def transcribe_audio(self, audio_file_path: str) -> Optional[str]:
        """
        Transcribe audio file to text using speech recognition
        """
        try:
            with sr.AudioFile(audio_file_path) as source:
                audio_data = self.recognizer.record(source)
                
            # Use Google Speech Recognition (can be replaced with other engines)
            text = self.recognizer.recognize_google(
                audio_data, 
                language=self.language
            )
            
            return text
            
        except sr.UnknownValueError:
            print("Google Speech Recognition could not understand audio")
            return None
        except sr.RequestError as e:
            print(f"Could not request results from Google Speech Recognition service; {e}")
            return None
        except Exception as e:
            print(f"Error transcribing audio: {e}")
            return None
    
    def validate_audio_file(self, audio_file_path: str) -> bool:
        """
        Validate audio file format and duration
        """
        try:
            with sr.AudioFile(audio_file_path) as source:
                duration = source.DURATION
                
            if duration < settings.MIN_AUDIO_DURATION:
                print(f"Audio too short: {duration}s < {settings.MIN_AUDIO_DURATION}s")
                return False
                
            if duration > settings.MAX_AUDIO_DURATION:
                print(f"Audio too long: {duration}s > {settings.MAX_AUDIO_DURATION}s")
                return False
                
            return True
            
        except Exception as e:
            print(f"Error validating audio file: {e}")
            return False

asr_service = ASRService()
