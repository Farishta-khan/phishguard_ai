"""Agent for analyzing URLs and domains for phishing indicators."""

import json
import logging
from typing import List, Dict, Any

from openai import OpenAI, OpenAIError

from src.tools.url_checker import is_valid_url, is_shortened_url, is_ip_based_url, has_fake_https
from src.tools.domain_analyzer import get_domain_info, has_suspicious_tld, has_excessive_subdomains, is_typosquatting
from src.config.settings import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)

class URLAnalysisAgent:
    """
    Agent that analyzes a list of URLs and assesses their phishing risk
    using rule-based techniques.
    """
    
    def __init__(self):
        """Initializes the URLAnalysisAgent with the OpenAI client."""
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
        
    def analyze_urls(self, urls: List[str]) -> Dict[str, Any]:
        """
        Analyzes a list of URLs for common phishing tactics.
        
        Args:
            urls (List[str]): List of URLs to analyze.
            
        Returns:
            Dict[str, Any]: Dictionary containing risk score, detected threats, 
                            suspicious domains, and an analysis summary.
        """
        if not urls:
            return {
                "url_risk_score": 0,
                "detected_threats": [],
                "suspicious_domains": [],
                "analysis_summary": "No URLs provided for analysis."
            }
            
        total_risk_score = 0
        detected_threats = set()
        suspicious_domains = set()
        
        for raw_url in urls:
            # Ensure URL has a scheme for validation and parsing
            url = raw_url
            if not url.startswith("http://") and not url.startswith("https://"):
                url = "http://" + url
                
            if not is_valid_url(url):
                detected_threats.add("Invalid or malformed URL detected")
                continue
                
            domain_info = get_domain_info(url)
            
            # Construct full host representation
            full_domain = f"{domain_info['domain']}.{domain_info['suffix']}"
            if domain_info['subdomain']:
                full_domain = f"{domain_info['subdomain']}.{full_domain}"
                
            url_threats = []
            
            # 1. IP-based URL
            if is_ip_based_url(url):
                url_threats.append("IP-based URL (bypasses domain filters)")
                total_risk_score += 40
                
            # 2. Shortened URL
            if is_shortened_url(url):
                url_threats.append("Shortened URL (hides true destination)")
                total_risk_score += 20
                
            # 3. Fake HTTPS Pattern
            if has_fake_https(url):
                url_threats.append("Fake HTTPS pattern in domain name")
                total_risk_score += 30
                
            # 4. Suspicious TLD
            if has_suspicious_tld(domain_info):
                url_threats.append(f"Suspicious TLD (.{domain_info['suffix']})")
                total_risk_score += 25
                
            # 5. Excessive Subdomains
            if has_excessive_subdomains(domain_info):
                url_threats.append("Excessive subdomains (common in phishing)")
                total_risk_score += 20
                
            # 6. Typosquatting / Brand Impersonation
            if is_typosquatting(domain_info):
                url_threats.append("Potential typosquatting or brand impersonation")
                total_risk_score += 40
                
            # Record threats if any found
            if url_threats:
                detected_threats.update(url_threats)
                suspicious_domains.add(full_domain)
                
        # Normalize risk score to a maximum of 100
        rule_risk_score = min(total_risk_score, 100)
        
        # Determine human-readable summary
        if rule_risk_score == 0:
            analysis_summary = "All URLs appear structurally safe."
        elif rule_risk_score < 40:
            analysis_summary = "Minor suspicious indicators found in URLs."
        elif rule_risk_score < 70:
            analysis_summary = "Moderate risk: URLs exhibit several common phishing characteristics."
        else:
            analysis_summary = "High risk: URLs strongly match phishing patterns (e.g., typosquatting, IP-based, suspicious TLDs)."

        fallback_result = {
            "url_status": "Safe" if rule_risk_score < 40 else "Suspicious",
            "risk_score": rule_risk_score,
            "redirect_risk": "Low",
            "domain_analysis": "Rule-based analysis applied.",
            "phishing_indicators": list(detected_threats),
            "final_decision": "WARN" if rule_risk_score >= 40 else "ALLOW",
            "user_warning_message": analysis_summary,
            # Legacy mapping
            "url_risk_score": rule_risk_score,
            "detected_threats": list(detected_threats),
            "suspicious_domains": list(suspicious_domains),
            "analysis_summary": analysis_summary
        }

        if not self.client:
            logger.warning("OpenAI API key not found. Using rule-based fallback for URLs.")
            return fallback_result

        prompt = f"""
You are a real-time cybersecurity URL inspection engine simulating a browser extension security system.

Your job is to analyze URLs BEFORE user interaction and detect whether they are safe or malicious.

## What you must analyze:

1. Domain Analysis:
- Detect spoofed or fake domains (e.g., g00gle.com, paypa1.com)
- Detect suspicious subdomains (login.bank.fake.com)

2. Redirect Detection:
- Identify shortened URLs (bit.ly, tinyurl, etc.)
- Flag multi-step redirects as high risk

3. Reputation Signals:
- Newly created or unknown domains = risk
- Random character domains = suspicious
- Free hosting domains (.tk, .xyz, etc.) = warning

4. Phishing Indicators:
- Fake login pages
- Payment/OTP collection pages
- Urgency-based manipulation ("verify immediately")

5. Risk Scoring:
- Output risk score (0-100)
- Classify: Safe / Suspicious / Dangerous / Blocked

Here is the URL data and preliminary rule-based findings:
URLs to analyze: {urls}
Preliminary Threats Detected: {list(detected_threats)}
Suspicious Domains Flagged: {list(suspicious_domains)}

Respond strictly with valid JSON. The JSON must exactly match the following structure:
{{
    "url_status": "<Safe | Suspicious | Dangerous | Blocked>",
    "risk_score": <int 0-100>,
    "redirect_risk": "<Low | Medium | High>",
    "domain_analysis": "<Details on domain spoofing or reputation>",
    "phishing_indicators": ["list", "of", "indicators"],
    "final_decision": "<ALLOW | WARN | BLOCK>",
    "user_warning_message": "<Message to show the user>"
}}
"""
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a cybersecurity expert analyzing URLs. Output strictly in JSON format."},
                    {"role": "user", "content": prompt.strip()}
                ],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            if not result_text:
                raise ValueError("Empty response from OpenAI.")
                
            result_json = json.loads(result_text)
            
            expected_keys = ["url_status", "risk_score", "redirect_risk", "domain_analysis", "phishing_indicators", "final_decision", "user_warning_message"]
            for key in expected_keys:
                if key not in result_json:
                    result_json[key] = fallback_result[key]
                    
            # Map back to old keys
            result_json["url_risk_score"] = result_json.get("risk_score", rule_risk_score)
            
            # Combine rule-based threats with AI indicators
            combined_threats = list(set(list(detected_threats) + result_json.get("phishing_indicators", [])))
            result_json["detected_threats"] = combined_threats
            
            result_json["suspicious_domains"] = list(suspicious_domains)
            result_json["analysis_summary"] = result_json.get("user_warning_message", analysis_summary)
            
            return result_json
            
        except (OpenAIError, json.JSONDecodeError, Exception) as e:
            logger.error(f"Error in URL LLM analysis: {str(e)}")
            return fallback_result
