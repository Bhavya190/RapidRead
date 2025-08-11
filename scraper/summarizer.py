import logging
from typing import Optional

logger = logging.getLogger(__name__)

class NewsSummarizer:
    """News summarization with graceful fallback when transformers unavailable"""
    
    def __init__(self):
        self.summarizer = None
        self._initialize_model()
    
    def _initialize_model(self):
        """Initialize the summarization model with fallback"""
        try:
            # Try to import required libraries
            from transformers import pipeline
            import torch
            
            # Try to initialize the model
            self.summarizer = pipeline(
                "summarization",
                model="facebook/bart-large-cnn",
                device=-1  # Use CPU
            )
            logger.info("✅ Summarization model initialized successfully")
            
        except ImportError as e:
            logger.warning(f"⚠️ Transformers/torch not available: {e}")
            self.summarizer = None
            
        except Exception as e:
            logger.warning(f"⚠️ Model initialization failed: {e}")
            try:
                # Try smaller model as fallback
                from transformers import pipeline
                self.summarizer = pipeline(
                    "summarization",
                    model="sshleifer/distilbart-cnn-12-6",
                    device=-1
                )
                logger.info("✅ Fallback summarization model initialized")
            except Exception as e2:
                logger.error(f"❌ All model initialization failed: {e2}")
                self.summarizer = None
    
    def summarize_text(self, text: str, max_length: int = 150, min_length: int = 50) -> Optional[str]:
        """Summarize text with fallback to extractive summary"""
        if not text or len(text.strip()) < 50:
            return text[:max_length] if text else ""
        
        # If model is available, use it
        if self.summarizer:
            try:
                cleaned_text = self._clean_text(text)
                if len(cleaned_text) > 1024:
                    cleaned_text = cleaned_text[:1024]
                
                summary = self.summarizer(
                    cleaned_text,
                    max_length=max_length,
                    min_length=min_length,
                    do_sample=False
                )
                
                if summary and len(summary) > 0:
                    return summary[0]['summary_text']
                    
            except Exception as e:
                logger.warning(f"⚠️ Model summarization failed: {e}")
        
        # Fallback to extractive summary
        return self._fallback_summary(text, max_length)
    
    def _clean_text(self, text: str) -> str:
        """Clean text for better summarization"""
        text = ' '.join(text.split())
        text = text.replace('\n', ' ').replace('\t', ' ')
        return text
    
    def _fallback_summary(self, text: str, max_length: int) -> str:
        """Simple extractive summary when model unavailable"""
        if not text:
            return ""
        
        sentences = text.split('. ')
        summary = ""
        
        for sentence in sentences:
            if len(summary + sentence) < max_length:
                summary += sentence + ". "
            else:
                break
        
        return summary.strip() or text[:max_length]

# Global instance
_summarizer_instance = None

def get_summarizer():
    """Get global summarizer instance"""
    global _summarizer_instance
    if _summarizer_instance is None:
        _summarizer_instance = NewsSummarizer()
    return _summarizer_instance
