"""
AI Provider abstraction layer supporting multiple AI services.
Supports: Google Gemini (free), Anthropic Claude, OpenAI, etc.
"""
import os
import logging
import warnings
from typing import Optional
from abc import ABC, abstractmethod

# Suppress deprecation warning for google.generativeai
warnings.filterwarnings("ignore", category=FutureWarning, module="google.generativeai")

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    def generate_content(self, prompt: str, max_tokens: int = 4096) -> str:
        """Generate content from a prompt."""
        pass

class GeminiProvider(AIProvider):
    """Google Gemini AI provider (free tier available)."""
    
    def __init__(self, api_key: Optional[str] = None):
        # Get API key from parameter, config settings, or environment variable
        if not api_key:
            try:
                from config import settings
                api_key = settings.GEMINI_API_KEY
            except Exception:
                pass
        
        if not api_key:
            api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable not set. "
                "Get a free API key from: https://makersuite.google.com/app/apikey"
            )
        
        # Use the existing google.generativeai package (it still works)
        # The deprecation warning is just informational
        try:
            import google.generativeai as genai
            self.genai = genai
        except ImportError:
            raise ImportError(
                "google-generativeai package not installed. "
                "Install it with: pip install google-generativeai"
            )
        
        genai.configure(api_key=api_key)
        
        # List available models and find one that supports generateContent
        model_initialized = False
        try:
            available_models = genai.list_models()
            logger.info("Checking available Gemini models...")
            
            # Try to find a model that supports generateContent
            for model in available_models:
                if 'generateContent' in model.supported_generation_methods:
                    model_name = model.name.split('/')[-1]  # Extract just the model name
                    try:
                        self.model = genai.GenerativeModel(model_name)
                        logger.info(f"Gemini provider initialized with model: {model_name}")
                        model_initialized = True
                        break
                    except Exception as e:
                        logger.debug(f"Failed to initialize {model_name}: {e}")
                        continue
        except Exception as e:
            logger.warning(f"Could not list models: {e}")
        
        # If listing didn't work, try common model names
        if not model_initialized:
            model_names = [
                'gemini-pro',  # Original free tier model
                'gemini-1.5-flash',
                'gemini-1.5-pro',
            ]
            
            for model_name in model_names:
                try:
                    self.model = genai.GenerativeModel(model_name)
                    logger.info(f"Gemini provider initialized with model: {model_name}")
                    model_initialized = True
                    break
                except Exception as e:
                    logger.debug(f"Failed to load {model_name}: {e}")
                    continue
        
        if not model_initialized:
            raise ValueError(
                "Could not initialize any Gemini model. "
                "Please check your API key and ensure it has access to Gemini models. "
                "Get a free API key at: https://makersuite.google.com/app/apikey"
            )
    
    def generate_content(self, prompt: str, max_tokens: int = 4096) -> str:
        """Generate content using Gemini."""
        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'max_output_tokens': min(max_tokens, 8192),  # Gemini max is 8192
                    'temperature': 0.7,
                }
            )
            return response.text
        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise

class AnthropicProvider(AIProvider):
    """Anthropic Claude AI provider."""
    
    def __init__(self, api_key: Optional[str] = None):
        try:
            import anthropic
            self.anthropic = anthropic
        except ImportError:
            raise ImportError(
                "anthropic package not installed. "
                "Install it with: pip install anthropic"
            )
        
        api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"
        logger.info("Anthropic provider initialized")
    
    def generate_content(self, prompt: str, max_tokens: int = 4096) -> str:
        """Generate content using Claude."""
        try:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            return message.content[0].text
        except Exception as e:
            logger.error(f"Anthropic API error: {str(e)}")
            raise

class OpenAIProvider(AIProvider):
    """OpenAI GPT provider."""
    
    def __init__(self, api_key: Optional[str] = None):
        try:
            import openai
            self.openai = openai
        except ImportError:
            raise ImportError(
                "openai package not installed. "
                "Install it with: pip install openai"
            )
        
        api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY environment variable not set")
        
        self.client = openai.OpenAI(api_key=api_key)
        self.model = "gpt-3.5-turbo"
        logger.info("OpenAI provider initialized")
    
    def generate_content(self, prompt: str, max_tokens: int = 4096) -> str:
        """Generate content using OpenAI."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=max_tokens
            )
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise

def get_ai_provider(provider_name: Optional[str] = None) -> AIProvider:
    """
    Factory function to get the appropriate AI provider.
    
    Args:
        provider_name: Name of the provider ('gemini', 'anthropic', 'openai')
                     If None, auto-detects based on available API keys.
    
    Returns:
        AIProvider instance
    """
    # Get provider name from parameter, config, or environment
    if not provider_name:
        try:
            from config import settings
            provider_name = settings.AI_PROVIDER.lower()
        except Exception:
            provider_name = os.getenv("AI_PROVIDER", "gemini").lower()
    
    # Auto-detect provider if not specified
    if provider_name == "auto":
        # Check config settings first, then environment variables
        try:
            from config import settings
            if settings.GEMINI_API_KEY:
                provider_name = "gemini"
            elif settings.ANTHROPIC_API_KEY:
                provider_name = "anthropic"
            elif settings.OPENAI_API_KEY:
                provider_name = "openai"
        except Exception:
            pass
        
        # Fallback to environment variables
        if provider_name == "auto":
            if os.getenv("GEMINI_API_KEY"):
                provider_name = "gemini"
            elif os.getenv("ANTHROPIC_API_KEY"):
                provider_name = "anthropic"
            elif os.getenv("OPENAI_API_KEY"):
                provider_name = "openai"
            else:
                raise ValueError(
                    "No AI provider API key found. "
                    "Set GEMINI_API_KEY, ANTHROPIC_API_KEY, or OPENAI_API_KEY in .env file"
                )
    
    if provider_name == "gemini":
        return GeminiProvider()
    elif provider_name == "anthropic" or provider_name == "claude":
        return AnthropicProvider()
    elif provider_name == "openai" or provider_name == "gpt":
        return OpenAIProvider()
    else:
        raise ValueError(
            f"Unknown provider: {provider_name}. "
            "Supported providers: 'gemini', 'anthropic', 'openai'"
        )

