from typing import Optional
from deep_translator import GoogleTranslator

class TranslationError(Exception):
    """Custom exception for translation errors."""
    pass

class TranslatorService:
    """
    Service to handle text translation.
    Uses deep-translator (Google Translate) for robust Python 3.13 supports.
    """
    def __init__(self):
        pass

    def translate_text(self, text: str, target_lang: str = 'en') -> Optional[str]:
        """
        Translates text to the target language.
        """
        if not text:
            return None
            
        try:
            # GoogleTranslator is stateless, can instantiate here or in __init__
            translator = GoogleTranslator(source='auto', target=target_lang)
            return translator.translate(text)
        except Exception as e:
             # In production, log this error properly
             print(f"Translation failed via deep-translator: {e}")
             return text 
