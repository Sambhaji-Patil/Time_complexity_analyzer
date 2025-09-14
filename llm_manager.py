import os
import logging
from typing import Optional, Dict, Any
import google.generativeai as genai
import groq
import openai
from dotenv import load_dotenv
from config import LLM_MODELS, LLM_PROVIDER_ORDER

load_dotenv()

class LLMService:
    """Base class for LLM services"""
    
    def __init__(self, name: str):
        self.name = name
    
    def generate_response(self, prompt: str) -> str:
        raise NotImplementedError
    
    def is_available(self) -> bool:
        raise NotImplementedError

class GeminiService(LLMService):
    """Gemini LLM service"""
    
    def __init__(self):
        super().__init__("Gemini")
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
            model_name = LLM_MODELS.get("gemini", {}).get("model_name", "gemini-2.5-flash")
            self.model = genai.GenerativeModel(model_name)
    
    def is_available(self) -> bool:
        return bool(self.api_key)
    
    def generate_response(self, prompt: str) -> str:
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            logging.error(f"Gemini API error: {e}")
            raise

class GroqService(LLMService):
    """Groq LLM service"""
    
    def __init__(self):
        super().__init__("Groq")
        self.api_key = os.getenv("GROQ_API_KEY")
        if self.api_key:
            try:
                self.client = groq.Groq(api_key=self.api_key)
            except Exception as e:
                logging.error(f"Failed to initialize Groq client: {e}")
                self.client = None
    
    def is_available(self) -> bool:
        return bool(self.api_key and hasattr(self, 'client') and self.client is not None)
    
    def generate_response(self, prompt: str) -> str:
        try:
            model_name = LLM_MODELS.get("groq", {}).get("model_name", "llama-3.1-8b-instant")
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                model=model_name,
            )
            return chat_completion.choices[0].message.content
        except Exception as e:
            logging.error(f"Groq API error: {e}")
            raise

class OpenAIService(LLMService):
    """OpenAI LLM service"""
    
    def __init__(self):
        super().__init__("OpenAI")
        self.api_key = os.getenv("OPENAI_API_KEY")
        if self.api_key:
            try:
                self.client = openai.OpenAI(api_key=self.api_key)
            except Exception as e:
                logging.error(f"Failed to initialize OpenAI client: {e}")
                self.client = None
    
    def is_available(self) -> bool:
        return bool(self.api_key and hasattr(self, 'client') and self.client is not None)
    
    def generate_response(self, prompt: str) -> str:
        try:
            cfg = LLM_MODELS.get("openai", {})
            response = self.client.chat.completions.create(
                model=cfg.get("model_name", "gpt-3.5-turbo"),
                messages=[{"role": "user", "content": prompt}],
                max_tokens=cfg.get("max_tokens", 1000),
                temperature=cfg.get("temperature", 0.7)
            )
            return response.choices[0].message.content
        except Exception as e:
            logging.error(f"OpenAI API error: {e}")
            raise

class LLMManager:
    """Manages fallback between different LLM services"""
    
    def __init__(self):
        # Initialize services in order of preference
        self.services = []
        
        # Try to initialize each service based on configured order
        provider_map = {
            "gemini": GeminiService,
            "groq": GroqService,
            "openai": OpenAIService
        }
        for provider in LLM_PROVIDER_ORDER:
            cls = provider_map.get(provider.lower())
            if not cls:
                logging.warning(f"Unknown LLM provider in order list: {provider}")
                continue
            try:
                service_instance = cls()
                self.services.append(service_instance)
            except Exception as e:
                logging.error(f"Failed to initialize {provider} service: {e}")
        
        # Filter to only available services
        self.available_services = [s for s in self.services if s.is_available()]
        
        if not self.available_services:
            logging.warning("No LLM services are available. The app will show appropriate error messages.")
            self.available_services = []
    
    def generate_response(self, prompt: str) -> Dict[str, Any]:
        """
        Try to generate response using available services in fallback order
        Returns dict with response and service used
        """
        if not self.available_services:
            return {
                "response": "No LLM services are available. Please check your API configuration.",
                "service_used": None,
                "success": False
            }
        
        last_error = None
        
        for service in self.available_services:
            try:
                logging.info(f"Trying {service.name}...")
                response = service.generate_response(prompt)
                logging.info(f"Successfully got response from {service.name}")
                return {
                    "response": response,
                    "service_used": service.name,
                    "success": True
                }
            except Exception as e:
                last_error = e
                logging.warning(f"{service.name} failed: {e}")
                continue
        
        # All services failed
        return {
            "response": f"All LLM services failed. Last error: {last_error}",
            "service_used": None,
            "success": False
        }
    
    def get_available_services(self) -> list:
        """Return list of available service names"""
        return [service.name for service in self.available_services]