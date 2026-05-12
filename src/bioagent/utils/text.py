"""
Text processing utilities for BioAgent
"""

import re


def clean_text(text: str) -> str:
    """
    Clean and normalize text
    
    Args:
        text: Input text string
        
    Returns:
        Cleaned text string
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove leading/trailing whitespace
    text = text.strip()
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s.,!?;:\-\'"()]', '', text)
    
    return text


def extract_keywords(text: str, top_n: int = 10) -> list:
    """
    Extract keywords from text using simple frequency analysis
    
    Args:
        text: Input text
        top_n: Number of top keywords to return
        
    Returns:
        List of keyword strings
    """
    if not text or not isinstance(text, str):
        return []
    
    # Convert to lowercase and split into words
    words = text.lower().split()
    
    # Remove common stop words
    stop_words = {
        'the', 'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
        'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'should', 'may', 'might', 'shall', 'can', 'need', 'dare', 'ought',
        'used', 'to', 'of', 'in', 'for', 'on', 'with', 'at', 'by', 'from',
        'as', 'into', 'through', 'during', 'before', 'after', 'above', 'below',
        'between', 'out', 'off', 'over', 'under', 'again', 'further', 'then',
        'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all', 'each',
        'few', 'more', 'most', 'other', 'some', 'such', 'no', 'nor', 'not',
        'only', 'own', 'same', 'so', 'than', 'too', 'very', 'just', 'and',
        'but', 'if', 'or', 'because', 'until', 'while', 'this', 'that', 'these',
        'those', 'it', 'its', 'we', 'our', 'you', 'your', 'he', 'his', 'she',
        'her', 'they', 'their', 'what', 'which', 'who', 'whom'
    }
    
    # Filter words
    filtered_words = [
        word for word in words 
        if len(word) > 2 and word not in stop_words and word.isalpha()
    ]
    
    # Count frequencies
    word_freq = {}
    for word in filtered_words:
        word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency and return top N
    sorted_keywords = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    
    return [keyword for keyword, count in sorted_keywords[:top_n]]


def summarize_text(text: str, max_sentences: int = 3) -> str:
    """
    Create a simple extractive summary by selecting important sentences
    
    Args:
        text: Input text to summarize
        max_sentences: Maximum number of sentences in summary
        
    Returns:
        Summary string
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    
    if len(sentences) <= max_sentences:
        return text.strip()
    
    # Simple scoring based on sentence length and position
    scored_sentences = []
    for i, sent in enumerate(sentences):
        # Score based on length (prefer medium-length sentences)
        length_score = min(len(sent.split()), 30) / 30.0
        
        # Position score (prefer beginning and end)
        if i == 0:
            position_score = 1.0
        elif i == len(sentences) - 1:
            position_score = 0.8
        else:
            position_score = 0.5
        
        total_score = length_score * 0.6 + position_score * 0.4
        scored_sentences.append((sent.strip(), total_score))
    
    # Sort by score and select top sentences
    scored_sentences.sort(key=lambda x: x[1], reverse=True)
    selected = scored_sentences[:max_sentences]
    
    # Reconstruct in original order
    original_order = {sent: score for sent, score in selected}
    summary_parts = [sent for sent in sentences if sent.strip() in original_order]
    
    return ' '.join(summary_parts[:max_sentences])