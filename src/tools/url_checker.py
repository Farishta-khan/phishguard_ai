"""URL analysis and validation utilities."""

import re
import validators
from urllib.parse import urlparse

def is_valid_url(url: str) -> bool:
    """
    Checks if a string is a formally valid URL.
    
    Args:
        url (str): The URL to validate.
        
    Returns:
        bool: True if valid, False otherwise.
    """
    # validators.url returns a ValidationFailure object if invalid, not simply False
    return validators.url(url) is True

def is_shortened_url(url: str) -> bool:
    """
    Detects if a URL is from a known link shortener.
    
    Args:
        url (str): The URL to check.
        
    Returns:
        bool: True if it's a shortened URL, False otherwise.
    """
    shorteners = {
        "bit.ly", "goo.gl", "t.co", "tinyurl.com", "ow.ly", 
        "is.gd", "buff.ly", "adf.ly", "bit.do", "mcaf.ee", "su.pr"
    }
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    
    # Strip optional www.
    if domain.startswith("www."):
        domain = domain[4:]
        
    return domain in shorteners

def is_ip_based_url(url: str) -> bool:
    """
    Detects if the URL uses an IP address instead of a domain name.
    
    Args:
        url (str): The URL to check.
        
    Returns:
        bool: True if IP-based, False otherwise.
    """
    parsed = urlparse(url)
    domain = parsed.netloc.lower()
    domain = domain.split(':')[0]  # Remove port if present
    
    # Check if domain consists only of numbers and dots (IPv4)
    ipv4_pattern = re.compile(r'^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$')
    return bool(ipv4_pattern.match(domain))

def has_fake_https(url: str) -> bool:
    """
    Detects fake HTTPS patterns (e.g., http://https-secure-login.com).
    
    Args:
        url (str): The URL to check.
        
    Returns:
        bool: True if a fake HTTPS pattern is detected, False otherwise.
    """
    parsed = urlparse(url)
    if parsed.scheme == "http" and "https" in parsed.netloc:
        return True
    return False
