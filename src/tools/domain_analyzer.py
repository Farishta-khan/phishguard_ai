"""Domain analysis utilities for phishing detection."""

import tldextract
from typing import Dict

def get_domain_info(url: str) -> Dict[str, str]:
    """
    Extracts subdomain, domain, and TLD from a URL.
    
    Args:
        url (str): The URL to process.
        
    Returns:
        Dict[str, str]: Dictionary containing subdomain, domain, and suffix.
    """
    extracted = tldextract.extract(url)
    return {
        "subdomain": extracted.subdomain,
        "domain": extracted.domain,
        "suffix": extracted.suffix
    }

def has_suspicious_tld(domain_info: Dict[str, str]) -> bool:
    """
    Checks if the TLD (suffix) is commonly used for abuse/phishing.
    
    Args:
        domain_info (Dict[str, str]): Output from get_domain_info.
        
    Returns:
        bool: True if TLD is highly suspicious.
    """
    suspicious_tlds = {
        "zip", "mov", "link", "xyz", "top", "club", 
        "work", "gq", "ml", "cf", "tk", "ga", "loan", "men", "click"
    }
    return domain_info["suffix"].lower() in suspicious_tlds

def has_excessive_subdomains(domain_info: Dict[str, str], threshold: int = 3) -> bool:
    """
    Detects if a domain has an unusually high number of subdomains.
    
    Args:
        domain_info (Dict[str, str]): Output from get_domain_info.
        threshold (int): Subdomain depth threshold.
        
    Returns:
        bool: True if subdomain parts exceed the threshold.
    """
    subdomain = domain_info["subdomain"]
    if not subdomain:
        return False
        
    parts = subdomain.split('.')
    return len(parts) >= threshold

def is_typosquatting(domain_info: Dict[str, str]) -> bool:
    """
    Basic heuristic detection of typosquatting on common high-value domains.
    Checks for embedded brand names or simple leetspeak substitutions.
    
    Args:
        domain_info (Dict[str, str]): Output from get_domain_info.
        
    Returns:
        bool: True if typosquatting indicators are found.
    """
    domain = domain_info["domain"].lower()
    target_brands = [
        "paypal", "google", "apple", "microsoft", "amazon", 
        "facebook", "netflix", "bank", "chase", "wells"
    ]
    
    # 1. Brand explicitly embedded in a longer domain (e.g., paypal-secure-login)
    for brand in target_brands:
        if brand in domain and domain != brand:
            return True
            
    # 2. Simple character substitution checks (e.g., g00gle, paypa1)
    replacements = {
        "0": "o", "1": "l", "3": "e", "@": "a"
    }
    normalized_domain = domain
    for k, v in replacements.items():
        normalized_domain = normalized_domain.replace(k, v)
        
    for brand in target_brands:
        if brand in normalized_domain and normalized_domain != brand:
            return True
            
    return False
