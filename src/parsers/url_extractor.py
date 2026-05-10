"""URL extraction utility module."""

import re
from typing import List

def extract_urls(text: str) -> List[str]:
    """
    Extracts URLs from a given raw text.
    
    Args:
        text (str): The raw input text.
        
    Returns:
        List[str]: A list of URLs extracted from the text.
    """
    if not text:
        return []
    
    # Standard regex for extracting URLs
    url_pattern = re.compile(
        r'(?:https?://|www\.)[^\s]+', 
        re.IGNORECASE
    )
    return url_pattern.findall(text)
