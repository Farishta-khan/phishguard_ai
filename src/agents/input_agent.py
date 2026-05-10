"""Input processing agent for analyzing potential phishing content."""

import re
from typing import Dict, Any, List

from src.parsers.text_cleaner import clean_text, extract_emails
from src.parsers.url_extractor import extract_urls

class InputProcessingAgent:
    """
    Agent responsible for preprocessing user-submitted phishing content.
    It cleans the text, extracts entities like URLs and emails, detects the 
    content type, and flags suspicious keywords and urgency language.
    """
    
    def __init__(self):
        """Initializes the InputProcessingAgent."""
        self.suspicious_keywords = [
            "password", "account", "verify", "suspend", "login", 
            "bank", "credit card", "update", "urgent", "immediate",
            "action required", "locked", "winner", "lottery", "prize",
            "gift card", "offer", "free", "claim"
        ]
        
        self.urgency_keywords = [
            "urgent", "immediately", "action required", "within 24 hours",
            "asap", "warning", "alert", "final notice", "suspended",
            "expires", "hurry", "act now"
        ]

    def _detect_content_type(self, text: str, urls: List[str], emails: List[str]) -> str:
        """
        Detects the type of content based on heuristics.
        
        Args:
            text (str): The raw text.
            urls (List[str]): Extracted URLs.
            emails (List[str]): Extracted emails.
            
        Returns:
            str: The detected content type.
        """
        lower_text = text.lower()
        
        # Check for fake job offer
        job_keywords = ["job", "salary", "hiring", "interview", "offer", "work from home", "remote work"]
        if any(kw in lower_text for kw in job_keywords) and ("whatsapp" in lower_text or "telegram" in lower_text or "recruiter" in lower_text):
            return "fake job offer"
            
        # Check for email content
        email_indicators = ["forwarded message", "subject:", "to:", "from:"]
        if any(ind in lower_text for ind in email_indicators):
            return "email"
            
        # Check for WhatsApp
        if "whatsapp" in lower_text or "wa.me" in lower_text:
            return "WhatsApp"
            
        # Check for SMS (Short text, typically contains a URL)
        if len(text) < 160 and urls:
            return "SMS"
            
        # Check for purely URL input
        cleaned_len = len(clean_text(text))
        if urls and len(urls[0]) > (cleaned_len * 0.8):
             return "URL"
             
        return "unknown"

    def _extract_suspicious_keywords(self, text: str) -> List[str]:
        """
        Extracts suspicious keywords from the text.
        
        Args:
            text (str): The raw text.
            
        Returns:
            List[str]: A list of matched suspicious keywords.
        """
        lower_text = text.lower()
        found = [kw for kw in self.suspicious_keywords if kw in lower_text]
        return found
        
    def _detect_urgency(self, text: str) -> bool:
        """
        Detects if urgency language is present.
        
        Args:
            text (str): The raw text.
            
        Returns:
            bool: True if urgency keywords are found, False otherwise.
        """
        lower_text = text.lower()
        return any(kw in lower_text for kw in self.urgency_keywords)

    def analyze_input(self, text: str) -> Dict[str, Any]:
        """
        Preprocesses and analyzes the user-submitted phishing content.
        
        Args:
            text (str): The raw input text.
            
        Returns:
            Dict[str, Any]: A dictionary containing structured preprocessing results.
        """
        if not text:
            return {
                "content_type": "unknown",
                "cleaned_text": "",
                "urls": [],
                "emails": [],
                "suspicious_keywords": [],
                "urgency_detected": False
            }
            
        # Clean text and extract entities
        cleaned = clean_text(text)
        urls = extract_urls(text)
        emails = extract_emails(text)
        
        # Analyze content
        content_type = self._detect_content_type(text, urls, emails)
        suspicious_kws = self._extract_suspicious_keywords(text)
        urgency = self._detect_urgency(text)
        
        return {
            "content_type": content_type,
            "cleaned_text": cleaned,
            "urls": urls,
            "emails": emails,
            "suspicious_keywords": suspicious_kws,
            "urgency_detected": urgency
        }
