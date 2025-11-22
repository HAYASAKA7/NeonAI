import os
import httpx
from openai import OpenAI, AzureOpenAI
from app.models import APISettings, TokenUsage

class OpenAIService:
    def __init__(self, user_id=None):
        self.user_id = user_id
        self.api_key = None
        self.base_url = None
        self.model = 'gpt-3.5-turbo'
        self.is_default_api = True  # Track if using default API
        self._initialize_client()
    
    def _initialize_client(self):
        """Initialize OpenAI client based on user settings or defaults"""
        if self.user_id:
            settings = APISettings.query.filter_by(user_id=self.user_id).first()
            if settings and not settings.use_default_api:
                self.api_key = settings.get_api_key()
                self.base_url = settings.base_url
                self.model = settings.model
                self.is_default_api = False  # User is using custom API
        
        # Fall back to default API (supports transferred APIs like yunai.chat)
        if not self.api_key:
            self.api_key = os.getenv('OPENAI_API_KEY')
            # Support for transferred APIs - default to OpenAI official if not specified
            self.base_url = os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1')
            self.is_default_api = True  # Using default API
        
        # Validate API key format
        if self.api_key:
            self.api_key = self.api_key.strip()
        
        # Validate base URL format
        if self.base_url:
            self.base_url = self.base_url.strip()
    
    def get_client(self):
        """Get OpenAI client instance that supports transferred APIs"""
        if not self.api_key:
            raise ValueError("OpenAI API key not configured. Please set OPENAI_API_KEY environment variable.")
        
        # Normalize base_url - remove trailing slash if present
        base_url = self.base_url.rstrip('/') if self.base_url else None
        
        print(f"[OpenAI Client] Initializing with:")
        print(f"  - Base URL: {base_url}")
        print(f"  - API Key: {self.api_key[:10]}... (masked)")
        print(f"  - Model: {self.model}")
        
        try:
            # Create a custom httpx client without proxy settings to avoid conflicts
            # This bypasses environment proxy detection which can cause httpx errors
            http_client = httpx.Client(
                verify=True,
                http2=False,
                mounts={
                    "https://": httpx.HTTPTransport(http2=False),
                    "http://": httpx.HTTPTransport(http2=False),
                }
            )
            
            # Create client with custom http_client
            client = OpenAI(
                api_key=self.api_key,
                base_url=base_url,
                http_client=http_client
            )
            print(f"[OpenAI Client] Successfully initialized with custom httpx client")
            return client
        except Exception as e:
            print(f"[OpenAI Client Error with custom client] {str(e)}")
            # Final fallback: try creating client without custom http_client
            try:
                print(f"[OpenAI Client] Trying without custom httpx client...")
                client = OpenAI(
                    api_key=self.api_key,
                    base_url=base_url
                )
                print(f"[OpenAI Client] Successfully initialized with default client")
                return client
            except Exception as e2:
                print(f"[OpenAI Client Error fallback] {str(e2)}")
                raise
    
    def chat_completion(self, messages, temperature=0.7, max_tokens=1000, stream=False):
        """
        Create a chat completion
        
        Args:
            messages: List of message dicts {'role': 'user'|'assistant', 'content': 'text'}
            temperature: Float between 0 and 2
            max_tokens: Max tokens in response
            stream: Boolean, whether to stream response
        
        Returns:
            Response object or generator if stream=True
        """
        try:
            client = self.get_client()
            
            # Log request details for debugging proxy APIs
            print(f"[OpenAI Service] Making request to {self.base_url} with model {self.model}")
            
            response = client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream
            )
            
            return response
        except Exception as e:
            error_msg = str(e)
            print(f"[OpenAI API Error] {error_msg}")
            raise Exception(f"OpenAI API error: {error_msg}")
    
    def validate_api_key(self, api_key, base_url=None):
        """Validate if API key is valid for transferred APIs or custom endpoints"""
        try:
            # Normalize base_url - support transferred APIs
            normalized_url = base_url.rstrip('/') if base_url else None
            
            print(f"[API Validation] Testing with Base URL: {normalized_url}")
            print(f"[API Validation] API Key: {api_key[:10]}... (masked)")
            
            # Create a custom httpx client to avoid proxy issues
            http_client = httpx.Client(
                verify=True,
                http2=False,
                timeout=30.0,  # 30 second timeout for validation
                mounts={
                    "https://": httpx.HTTPTransport(http2=False),
                    "http://": httpx.HTTPTransport(http2=False),
                }
            )
            
            client = OpenAI(
                api_key=api_key,
                base_url=normalized_url,
                http_client=http_client
            )
            
            # Make a simple call to test - shorter timeout and tokens for validation
            response = client.chat.completions.create(
                model='gpt-3.5-turbo',
                messages=[{'role': 'user', 'content': 'test'}],
                max_tokens=5
            )
            print(f"[API Validation] Success! Response received.")
            return True
        except Exception as e:
            error_msg = str(e)
            print(f"[API Validation] Error: {error_msg}")
            return False
    
    def list_models(self):
        """List available models from the API"""
        try:
            client = self.get_client()
            
            # Try to list models
            models_response = client.models.list()
            
            # Filter for chat-capable models (gpt-3.5-turbo, gpt-4, etc.)
            available_models = []
            for model in models_response.data:
                model_id = model.id
                available_models.append(model_id)
                # Include common chat models
                #if any(keyword in model_id for keyword in ['gpt-3.5', 'gpt-4', 'gpt-4o', 'gpt-5', 'turbo', 'claude', 'llama']):
                    #available_models.append(model_id)
            
            # Sort and remove duplicates
            available_models = sorted(list(set(available_models)))
            
            if available_models:
                print(f"[Models] Found {len(available_models)} available models: {available_models}")
                return available_models
            else:
                # If no models found by filtering, return default
                print(f"[Models] No models found by filtering, returning defaults")
                return ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo']
                
        except Exception as e:
            print(f"[Models Error] Failed to list models: {str(e)}")
            # Return common default models if API call fails
            return ['gpt-3.5-turbo', 'gpt-4', 'gpt-4-turbo']
    
    def estimate_tokens(self, text):
        """
        Estimate token count for text
        Simple estimation: ~1 token per 4 characters
        More accurate would use tiktoken library, but this is sufficient
        """
        # Rough estimation: average token ~4 characters
        return max(1, len(text) // 4)
    
    
    def count_message_tokens(self, messages):
        """Count total tokens in a list of messages"""
        total = 0
        for msg in messages:
            # Count content
            content = msg.get('content', '')
            total += self.estimate_tokens(content)
            # Add overhead per message (role, formatting, etc)
            total += 4
        return total
    
    def check_token_limit(self):
        """Check if user has tokens remaining (only for default API users)"""
        if not self.is_default_api or not self.user_id:
            return True, None  # No limit for custom API users
        
        remaining = TokenUsage.get_remaining_tokens(self.user_id)
        has_tokens = remaining > 0
        
        return has_tokens, remaining
    
    def record_token_usage(self, tokens):
        """Record token usage for user (only for default API users)"""
        if not self.is_default_api or not self.user_id:
            return  # Don't track custom API usage
        
        usage = TokenUsage.add_tokens(self.user_id, tokens)
        print(f"[Token Tracking] User {self.user_id} used {tokens} tokens. Total: {usage.tokens_used}/{usage.token_limit}")
    
    def generate_speech(self, text, voice='alloy', model='tts-1', format='mp3'):
        """
        Generate speech from text using OpenAI TTS API
        
        Args:
            text: The text to convert to speech
            voice: Voice to use (alloy, echo, fable, onyx, nova, shimmer)
            model: TTS model to use (tts-1 or tts-1-hd)
            format: Audio format (mp3, opus, aac, flac, pcm, wav)
                - 'mp3': Standard MP3 format (good for user input)
                - 'opus': High-quality Opus format (best for AI responses)
        
        Returns:
            Response object with audio stream
        """
        if not text or not text.strip():
            raise ValueError("Text cannot be empty")
        
        try:
            client = self.get_client()
            print(f"[TTS Service] Generating speech with voice: {voice}, model: {model}, format: {format}")
            
            response = client.audio.speech.create(
                model=model,
                voice=voice,
                input=text[:4096],  # API limit is 4096 characters
                response_format=format  # Support different audio formats
            )
            
            return response
        except Exception as e:
            print(f"[TTS Service Error] {str(e)}")
            raise

