import re
from collections import Counter
from typing import List, Dict

class TextAnalyzer:
    """
    Analyzes text for word frequency, excluding common stop words.
    """
    
    # Basic list of English stop words
    STOP_WORDS = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
        'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'this', 'that', 'these', 'those',
        'it', 'he', 'she', 'they', 'we', 'i', 'you'
    }

    def analyze_headers(self, headers: List[str]) -> Dict[str, int]:
        """
        Counts word frequency in a list of headers.
        """
        if not headers:
            return {}

        all_text = " ".join(headers).lower()
        # Remove punctuation
        cleaned_text = re.sub(r'[^\w\s]', '', all_text)
        words = cleaned_text.split()
        
        filtered_words = [
            word for word in words 
            if word not in self.STOP_WORDS and len(word) > 2
        ]
        
        return dict(Counter(filtered_words))

    def format_report(self, word_counts: Dict[str, int]) -> str:
        """
        Formats the word count dictionary into a readable string.
        """
        sorted_counts = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
        report_lines = ["Word Frequency Report:", "----------------------"]
        for word, count in sorted_counts:
             report_lines.append(f"{word}: {count}")
        return "\n".join(report_lines)
