import re
from indicnlp.tokenize import sentence_tokenize
import nltk
from typing import List, Dict

class TeluguProcessor:
    def __init__(self):
        # Telugu language code for Indic NLP
        self.LANG = 'te'
        
        # Download NLTK data if not already present
        try:
            nltk.data.find('tokenizers/punkt')
        except LookupError:
            nltk.download('punkt')

    def preprocess_text(self, text: str) -> str:
        """Clean and normalize Telugu text."""
        if not text:
            return ""
            
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Normalize Telugu punctuation
        text = text.replace('॥', '।')  # Normalize double danda to single danda
        
        return text

    def split_into_sentences(self, text: str) -> List[str]:
        """Split Telugu text into sentences using Indic NLP."""
        clean_text = self.preprocess_text(text)
        if not clean_text:
            return []
            
        try:
            sentences = sentence_tokenize.sentence_split(clean_text, self.LANG)
            return [sentence.strip() for sentence in sentences if sentence.strip()]
        except Exception as e:
            # Fallback to simple punctuation-based splitting
            sentences = re.split(r'[।?!\.]+', clean_text)
            return [sentence.strip() for sentence in sentences if sentence.strip()]

    def generate_qa_pairs(self, paragraph: str) -> List[Dict[str, str]]:
        """Generate simple Q&A pairs from a Telugu paragraph using rule-based approach."""
        qna_pairs = []

        # Step 1: Preprocess
        clean_text = self.preprocess_text(paragraph)
        if not clean_text:
            return qna_pairs

        # Step 2: Sentence splitting
        sentences = self.split_into_sentences(clean_text)

        # Step 3: Rule-based question generation
        for sent in sentences:
            # Rule 1: Year-based questions
            year_match = re.search(r'\d{4}', sent)
            if year_match:
                year = year_match.group()
                # Remove the year from the sentence to form the question
                question_base = re.sub(r'\d{4}', '', sent).strip()
                if question_base:
                    question = f"{question_base} ఎప్పుడు?"
                    qna_pairs.append({"question": question, "answer": year})

            # Rule 2: Location-based questions (Hyderabad example)
            if "హైదరాబాద్" in sent:
                question = "తెలంగాణ రాష్ట్ర రాజధాని ఏది?"
                qna_pairs.append({"question": question, "answer": "హైదరాబాద్"})

            # Rule 3: Person/name-based questions
            name_patterns = [
                r'(\w+) (\w+) చేస్తున్నారు',
                r'(\w+) (\w+) అని',
                r'(\w+) (\w+) గురించి'
            ]
            
            for pattern in name_patterns:
                match = re.search(pattern, sent)
                if match:
                    subject = match.group(1)
                    action = match.group(2)
                    question = f"{subject} ఏమి చేస్తున్నారు?"
                    qna_pairs.append({"question": question, "answer": sent})

            # Rule 4: Generic fallback - create questions from important words
            if not any([year_match, "హైదరాబాద్" in sent]):
                words = sent.split()
                if len(words) >= 3:
                    # Take first few words as subject
                    subject = " ".join(words[:min(3, len(words))])
                    question = f"{subject} గురించి ఏమిటి?"
                    qna_pairs.append({"question": question, "answer": sent})

        # Remove duplicates while preserving order
        seen = set()
        unique_pairs = []
        for pair in qna_pairs:
            pair_key = (pair["question"], pair["answer"])
            if pair_key not in seen:
                seen.add(pair_key)
                unique_pairs.append(pair)

        return unique_pairs

    def validate_telugu_text(self, text: str) -> Dict[str, any]:
        """Validate Telugu text input."""
        if not text or not text.strip():
            return {"valid": False, "error": "దయచేసి తెలుగు పేరాను నమోదు చేయండి"}

        clean_text = text.strip()
        
        if len(clean_text) < 20:
            return {"valid": False, "error": "పేరా కనీసం 20 అక్షరాలు ఉండాలి"}

        # Simple Telugu character check (approximate)
        telugu_chars = re.findall(r'[\u0C00-\u0C7F]', clean_text)
        telugu_ratio = len(telugu_chars) / len(clean_text) if clean_text else 0
        
        if telugu_ratio < 0.3:
            return {"valid": False, "error": "దయచేసి ప్రధానంగా తెలుగు అక్షరాలు మాత్రమే ఉపయోగించండి"}

        return {"valid": True, "error": None}

# Example usage and testing
if __name__ == "__main__":
    processor = TeluguProcessor()
    
    # Test with sample text
    sample_text = "తెలంగాణ రాష్ట్రం 2014 లో ఏర్పడింది. హైదరాబాద్ ఈ రాష్ట్ర రాజధాని."
    
    print("Input text:", sample_text)
    print("\nGenerated Q&A pairs:")
    
    qa_pairs = processor.generate_qa_pairs(sample_text)
    for i, pair in enumerate(qa_pairs, 1):
        print(f"{i}. Q: {pair['question']}")
        print(f"   A: {pair['answer']}")
        print()
