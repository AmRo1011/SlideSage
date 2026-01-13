"""LLM client for AI Quizzer.

Provides an OpenAI-compatible API client for question generation.
Follows Constitution Principle I: Security First - API keys from .env only.
"""

import json
from typing import Any

from openai import OpenAI
from openai import APIError, APIConnectionError, RateLimitError

from src.config import config


class LLMError(Exception):
    """Raised when LLM API call fails."""
    pass


class LLMClient:
    """OpenAI-compatible LLM client.
    
    Works with OpenAI, Azure OpenAI, Groq, and other compatible APIs.
    """
    
    def __init__(self):
        """Initialize the LLM client with configuration from environment."""
        # Validate configuration (with custom key support)
        is_valid, error = config.validate(use_custom=True)
        if not is_valid:
            raise LLMError(error)
        
        # Use the active API key (custom or default)
        self.client = OpenAI(
            api_key=config.get_active_api_key(),
            base_url=config.LLM_API_BASE,
        )
        self.model = config.LLM_MODEL
    
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        json_mode: bool = False
    ) -> str:
        """Generate a completion from the LLM.
        
        Args:
            system_prompt: The system message setting context
            user_prompt: The user message with the actual request
            max_tokens: Maximum tokens in the response
            temperature: Sampling temperature (0-2)
            json_mode: If True, request JSON output format
            
        Returns:
            The generated text response
            
        Raises:
            LLMError: If the API call fails
        """
        try:
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]
            
            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature,
            }
            
            # Add JSON mode if supported and requested
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}
            
            response = self.client.chat.completions.create(**kwargs)
            
            content = response.choices[0].message.content
            if content is None:
                raise LLMError("LLM returned empty response")
            
            return content.strip()
            
        except RateLimitError as e:
            raise LLMError(
                "Rate limit exceeded. Please wait a moment and try again."
            ) from e
        except APIConnectionError as e:
            raise LLMError(
                "Could not connect to LLM API. Please check your internet connection and API base URL."
            ) from e
        except APIError as e:
            raise LLMError(f"LLM API error: {str(e)}") from e
        except Exception as e:
            raise LLMError(f"Unexpected error calling LLM: {str(e)}") from e
    
    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        max_retries: int = 3
    ) -> list | dict:
        """Generate and parse a JSON response from the LLM.
        
        Args:
            system_prompt: The system message setting context
            user_prompt: The user message with the actual request
            max_tokens: Maximum tokens in the response
            temperature: Sampling temperature (0-2)
            max_retries: Number of retries on JSON parse failure
            
        Returns:
            Parsed JSON as a list or dict
            
        Raises:
            LLMError: If generation or parsing fails after retries
        """
        from src.generators.prompts import get_json_repair_prompt
        
        last_error = None
        response_text = ""
        
        for attempt in range(max_retries):
            try:
                response_text = self.generate(
                    system_prompt=system_prompt,
                    user_prompt=user_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    json_mode=False  # Not all providers support this
                )
                
                # Clean up potential markdown formatting
                response_text = self._clean_json_response(response_text)
                
                # Parse the JSON
                return json.loads(response_text)
                
            except json.JSONDecodeError as e:
                last_error = e
                
                # Try to repair the JSON
                if attempt < max_retries - 1:
                    repair_prompt = get_json_repair_prompt(response_text, str(e))
                    user_prompt = repair_prompt
                    system_prompt = "You are a JSON repair assistant. Return only valid JSON."
        
        raise LLMError(
            f"Failed to get valid JSON from LLM after {max_retries} attempts. "
            f"Last error: {str(last_error)}"
        )
    
    def _clean_json_response(self, text: str) -> str:
        """Clean up potential markdown or extra text from JSON response.
        
        Args:
            text: Raw response text
            
        Returns:
            Cleaned JSON string
        """
        text = text.strip()
        
        # Remove markdown code blocks
        if text.startswith("```json"):
            text = text[7:]
        elif text.startswith("```"):
            text = text[3:]
        
        if text.endswith("```"):
            text = text[:-3]
        
        text = text.strip()
        
        # Find the start of JSON array or object
        start_idx = -1
        if "[" in text and "{" in text:
            start_idx = min(text.find("["), text.find("{"))
        elif "[" in text:
            start_idx = text.find("[")
        elif "{" in text:
            start_idx = text.find("{")
        
        if start_idx > 0:
            text = text[start_idx:]
        
        # Find the end of JSON
        if text.startswith("["):
            end_idx = text.rfind("]")
            if end_idx != -1:
                text = text[:end_idx + 1]
        elif text.startswith("{"):
            end_idx = text.rfind("}")
            if end_idx != -1:
                text = text[:end_idx + 1]
        
        return text
