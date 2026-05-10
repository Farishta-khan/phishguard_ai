"""Text cleaning and generic entity extraction module."""

import re
from typing import List

def clean_text(text: str) -> str:
    """
    Cleans raw input text by normalizing whitespace.
    
    Args:
        text (str): The raw input text.
        
    Returns:
        str: The cleaned, normalized text.
    """
    if not text:
        return ""
    
    # Replace multiple whitespaces and newlines with a single space
    cleaned = re.sub(r'\s+', ' ', text)
    return cleaned.strip()

def extract_emails(text: str) -> List[str]:
    """
    Extracts email addresses from a given raw text.
    
    Args:
        text (str): The raw input text.
        
    Returns:
        List[str]: A list of email addresses extracted from the text.
    """
    if not text:
        return []
        
    # Standard regex for extracting email addresses
    email_pattern = re.compile(
        r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', 
        re.IGNORECASE
    )
    return email_pattern.findall(text)
