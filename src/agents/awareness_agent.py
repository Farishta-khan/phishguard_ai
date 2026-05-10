"""Security Awareness Agent for beginner-friendly explanations."""

import json
import logging
from typing import Dict, Any
from openai import OpenAI

from src.config.settings import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)

class SecurityAwarenessAgent:
    """Agent that translates technical threats into simple safety tips."""
    
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
        
    def _get_fallback_response(self) -> Dict[str, str]:
        """Safe default response if API fails."""
        return {
            "friendly_explanation": "This message looks suspicious and might be a trick. Please be careful!",
            "safety_tips": "Never share passwords or click unknown links."
        }
        
    def generate_explanation(self, ai_analysis: Dict[str, Any]) -> Dict[str, str]:
        """Generates a beginner-friendly explanation of the threat."""
        if not self.client:
            return self._get_fallback_response()
            
        prompt = f"""
You are a friendly, non-technical Cybersecurity Awareness Coach.
Explain this threat to an average computer user without using technical jargon.

Threat Info:
- Type: {ai_analysis.get('attack_category')}
- Risk: {ai_analysis.get('risk_level')}
- Summary: {ai_analysis.get('summary')}

Generate a JSON response strictly matching this structure:
{{
  "friendly_explanation": "A simple, comforting, and clear explanation of what the attackers are trying to do.",
  "safety_tips": "A simple tip on how to stay safe."
}}
"""
        try:
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an Awareness Coach. Output strictly in JSON format."},
                    {"role": "user", "content": prompt.strip()}
                ],
                temperature=0.5,
                response_format={"type": "json_object"}
            )
            result = json.loads(response.choices[0].message.content or "{}")
            
            return {
                "friendly_explanation": result.get("friendly_explanation", "This might be a scam."),
                "safety_tips": result.get("safety_tips", "Stay safe online and avoid unknown links.")
            }
        except Exception as e:
            logger.error(f"Awareness Agent Error: {e}")
            return self._get_fallback_response()
