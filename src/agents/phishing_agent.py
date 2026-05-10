"""Phishing Detection Agent powered by OpenAI."""

import json
import logging
from typing import Dict, Any
from openai import OpenAI, OpenAIError

from src.config.settings import OPENAI_API_KEY, OPENAI_MODEL

logger = logging.getLogger(__name__)

class PhishingDetectionAgent:
    """
    Agent responsible for analyzing processed text and determining phishing probability 
    using an LLM.
    """
    
    def __init__(self):
        """Initializes the PhishingDetectionAgent with the OpenAI client."""
        # Initialize client only if API key exists
        self.client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None
        
    def _get_fallback_response(self) -> Dict[str, Any]:
        """Provides a safe fallback response if the API call fails."""
        return {
            "primary_attack_type": "Safe",
            "secondary_attack_type": "None",
            "risk_score": 0,
            "confidence": 0,
            "scam_strategy": "None",
            "evidence": [],
            "explanation": "Analysis failed or API key missing. Defaulting to safe.",
            # Legacy mapped keys
            "phishing_probability": 0,
            "confidence_score": 0,
            "attack_category": "Safe",
            "detected_indicators": [],
            "risk_level": "Low",
            "summary": "Analysis failed or API key missing. Defaulting to safe."
        }
        
    def _build_prompt(self, processed_data: Dict[str, Any]) -> str:
        """
        Builds the modular prompt for the OpenAI API based on processed data.
        
        Args:
            processed_data (Dict[str, Any]): The data from the InputProcessingAgent.
            
        Returns:
            str: The formatted prompt.
        """
        prompt = f"""
You are a cybersecurity AI system specialized in cyber attack classification.

Your task is to analyze the given input (email, SMS, message, job offer, or text) and classify the exact type of cyber attack being attempted.

Do NOT only say "phishing". You must identify the specific attack category.

## Attack Categories (choose one or more):
- Credential Phishing
- Fake Job Scam
- OTP Scam
- Investment Fraud
- Social Engineering Impersonation
- Malware Delivery Attempt
- Lottery / Prize Scam
- Account Suspension Scam
- Safe / No Threat

## What you must do:
1. Identify primary attack type
2. Identify secondary attack type (if any)
3. Extract scam strategy used (urgency, fear, reward, authority, curiosity)
4. Highlight suspicious phrases or patterns
5. Provide risk score (0–100)
6. Provide confidence score (0–100)

Here is the preprocessed input data:
Content Type: {processed_data.get('content_type', 'unknown')}
Cleaned Text: {processed_data.get('cleaned_text', '')}
Extracted URLs: {', '.join(processed_data.get('urls', []))}
Extracted Emails: {', '.join(processed_data.get('emails', []))}
Suspicious Keywords: {', '.join(processed_data.get('suspicious_keywords', []))}
Urgency Detected: {processed_data.get('urgency_detected', False)}

Respond strictly with valid JSON. The JSON must exactly match the following structure:
{{
    "primary_attack_type": "<Primary Attack Type>",
    "secondary_attack_type": "<Secondary Attack Type or 'None'>",
    "risk_score": <int 0-100>,
    "confidence": <int 0-100>,
    "scam_strategy": "<Scam Strategy>",
    "evidence": ["list", "of", "suspicious", "phrases", "or", "patterns"],
    "explanation": "<Explanation of your classification>"
}}
"""
        return prompt.strip()

    def detect_phishing(self, processed_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyzes processed data to determine phishing probability.
        
        Args:
            processed_data (Dict[str, Any]): Dictionary containing preprocessed text data.
            
        Returns:
            Dict[str, Any]: The analysis result formatted as specified.
        """
        if not self.client:
            logger.warning("OpenAI API key not found. Using fallback response.")
            return self._get_fallback_response()
            
        prompt = self._build_prompt(processed_data)
        
        try:
            # We use JSON mode response format and low temperature for analytical output
            response = self.client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a cybersecurity expert analyzing inputs for phishing. Output strictly in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.0,
                response_format={"type": "json_object"}
            )
            
            result_text = response.choices[0].message.content
            if not result_text:
                raise ValueError("Empty response from OpenAI.")
                
            result_json = json.loads(result_text)
            
            # Ensure all required keys exist
            expected_keys = ["primary_attack_type", "secondary_attack_type", "risk_score", "confidence", "scam_strategy", "evidence", "explanation"]
            for key in expected_keys:
                if key not in result_json:
                    result_json[key] = self._get_fallback_response()[key]
                    
            # Map back to old expected keys for compatibility with UI and other agents
            risk_score = result_json.get("risk_score", 0)
            result_json["phishing_probability"] = risk_score
            result_json["confidence_score"] = result_json.get("confidence", 0)
            result_json["attack_category"] = result_json.get("primary_attack_type", "Safe")
            result_json["detected_indicators"] = result_json.get("evidence", [])
            result_json["risk_level"] = "Critical" if risk_score >= 90 else "High" if risk_score >= 70 else "Medium" if risk_score >= 30 else "Low"
            result_json["summary"] = result_json.get("explanation", "")
            
            return result_json
            
        except OpenAIError as e:
            logger.error(f"OpenAI API Error: {str(e)}")
            return self._get_fallback_response()
        except json.JSONDecodeError as e:
            logger.error(f"JSON Parse Error: {str(e)}")
            return self._get_fallback_response()
        except Exception as e:
            logger.error(f"Unexpected error in detect_phishing: {str(e)}")
            return self._get_fallback_response()
