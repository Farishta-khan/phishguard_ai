"""SOC Analyst Agent for technical incident reporting."""

import json
import logging
from typing import Dict, Any
from openai import OpenAI

from src.config.settings import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)

class SOCAnalystAgent:
    """Agent that generates technical incident reports and mitigation steps."""
    
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
        
    def _get_fallback_response(self) -> Dict[str, str]:
        """Returns safe default response if API is unavailable."""
        return {
            "incident_summary": "Analysis failed or API key missing. Proceed with caution.",
            "technical_details": "Unable to generate technical report.",
            "mitigation_steps": "1. Do not click any links.\n2. Do not provide personal information."
        }
        
    def generate_report(self, ai_analysis: Dict[str, Any], url_analysis: Dict[str, Any]) -> Dict[str, str]:
        """Generates a SOC incident report based on agent findings."""
        if not self.client:
            return self._get_fallback_response()
            
        prompt = f"""
You are a Lead SOC Analyst. Review the automated analysis and generate a concise incident report.

AI Analysis:
- Risk Level: {ai_analysis.get('risk_level')}
- Attack Category: {ai_analysis.get('attack_category')}
- Phishing Probability: {ai_analysis.get('phishing_probability')}%
- Summary: {ai_analysis.get('summary')}

URL Analysis:
- URL Risk Score: {url_analysis.get('url_risk_score')}
- Threats: {', '.join(url_analysis.get('detected_threats', []))}
- Suspicious Domains: {', '.join(url_analysis.get('suspicious_domains', []))}

Generate a JSON response strictly matching this structure:
{{
  "incident_summary": "High-level technical summary of the threat.",
  "technical_details": "Explanation of the phishing techniques observed.",
  "mitigation_steps": "Numbered list of recommended actions."
}}
"""
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a SOC Analyst. Output strictly in JSON format."},
                    {"role": "user", "content": prompt.strip()}
                ],
                temperature=0.2,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content or "{}")
            
            return {
                "incident_summary": result.get("incident_summary", "Summary not generated."),
                "technical_details": result.get("technical_details", "Details not generated."),
                "mitigation_steps": result.get("mitigation_steps", "No specific mitigation steps provided.")
            }
        except Exception as e:
            logger.error(f"SOC Agent Error: {e}")
            return self._get_fallback_response()
