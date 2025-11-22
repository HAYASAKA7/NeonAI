from typing import Dict, List, Any, Optional
import json
import re


class MusicAgent:
    """
    Music Agent that acts as a prompt enhancer and clarifier for music-related requests.
    
    This agent analyzes user intent and refines prompts before sending to OpenAI API.
    It does NOT use pre-saved responses, but instead intelligently enhances prompts
    to provide the AI with better context for music-related tasks.
    
    The agent helps identify:
    - Request category (recommendation, theory, analysis, generation, etc.)
    - Specific parameters and context
    - Required information to improve the prompt
    - Music-specific constraints and guidelines
    """
    
    def __init__(self, user_id=None):
        self.user_id = user_id
        
        # System prompt for the agent to analyze and enhance requests
        self.agent_system_prompt = (
            "You are NeonMusicAgent, a specialized music intent analyzer and prompt enhancer. "
            "Your role is to analyze music-related user requests and create enhanced prompts for an AI assistant. "
            "Identify the request category and provide structured guidance. "
            "Return a JSON object with: 'category', 'enhanced_prompt', 'context', and 'instructions'. "
            "Enhanced prompt should be clear, detailed, and ready for AI processing. "
            "Maintain accurate music terminology and context awareness."
        )
        
        # Request categories for routing
        self.request_categories = [
            "song_recommendation_genre",
            "song_recommendation_mood",
            "song_recommendation_artist",
            "song_recommendation_decade",
            "song_recommendation_language",
            "music_theory_explanation",
            "lyric_meaning_analysis",
            "find_similar_songs",
            "playlist_creation",
            "artist_information",
            "lyrics_generation",
            "general_music_chat"
        ]
    
    def analyze_intent(self, message: str) -> Dict[str, Any]:
        """
        Analyze user message and determine request category and parameters.
        
        Args:
            message: User's message about music
            
        Returns:
            Dictionary with category, parameters, and enhanced prompt
        """
        message_lower = message.lower()
        
        # Map keywords to categories
        category_map = {
            "song_recommendation_genre": ["genre", "rock", "pop", "jazz", "electronic", "hip-hop", "country", "r&b", "classical", "metal"],
            "song_recommendation_mood": ["mood", "feeling", "happy", "sad", "energetic", "relaxed", "motivated", "romantic", "chill", "uplifting"],
            "song_recommendation_artist": ["like", "similar to", "artist", "style of", "reminds me of"],
            "song_recommendation_decade": ["decade", "1960s", "1970s", "1980s", "1990s", "2000s", "2010s", "2020s", "from the"],
            "song_recommendation_language": ["language", "spanish", "french", "portuguese", "german", "japanese", "italian", "korean", "chinese"],
            "music_theory_explanation": ["theory", "chord", "scale", "rhythm", "melody", "harmony", "tempo", "key", "interval", "progression"],
            "lyric_meaning_analysis": ["meaning", "lyrics", "what does", "interpret", "analyze", "understand the lyrics"],
            "find_similar_songs": ["similar songs", "like the song", "recommendations similar to"],
            "playlist_creation": ["playlist", "workout", "study", "party", "relax", "romance", "road trip", "background"],
            "artist_information": ["tell me about", "who is", "biography", "artist info", "discography", "career"],
            "lyrics_generation": ["generate lyrics", "create lyrics", "write lyrics", "write a song"],
        }
        
        # Determine category based on keywords
        detected_category = "general_music_chat"
        for category, keywords in category_map.items():
            if any(keyword in message_lower for keyword in keywords):
                detected_category = category
                break
        
        # Extract specific parameters based on category
        parameters = self._extract_parameters(detected_category, message)
        
        return {
            "category": detected_category,
            "parameters": parameters,
            "original_message": message
        }
    
    def _extract_parameters(self, category: str, message: str) -> Dict[str, Any]:
        """
        Extract relevant parameters from message based on category.
        
        Args:
            category: Request category
            message: User message
            
        Returns:
            Dictionary of extracted parameters
        """
        message_lower = message.lower()
        params = {}
        
        # Extract genre
        genres = ["rock", "pop", "jazz", "electronic", "hip-hop", "country", "r&b", "classical", "metal", "indie", "folk"]
        for genre in genres:
            if genre in message_lower:
                params["genre"] = genre
                break
        
        # Extract mood
        moods = ["happy", "sad", "energetic", "relaxed", "motivated", "romantic", "chill", "uplifting", "dark", "melancholic"]
        for mood in moods:
            if mood in message_lower:
                params["mood"] = mood
                break
        
        # Extract decade
        decades = ["1960", "1970", "1980", "1990", "2000", "2010", "2020"]
        for decade in decades:
            if decade in message_lower:
                params["decade"] = decade
                break
        
        # Extract language
        languages = ["spanish", "french", "portuguese", "german", "japanese", "italian", "korean", "chinese"]
        for lang in languages:
            if lang in message_lower:
                params["language"] = lang
                break
        
        return params
    
    def enhance_prompt(self, message: str, category: str, parameters: Dict[str, Any]) -> str:
        """
        Enhance the user prompt with music-specific context and instructions.
        
        Args:
            message: Original user message
            category: Request category
            parameters: Extracted parameters
            
        Returns:
            Enhanced prompt ready for OpenAI API
        """
        
        # Base instructions for all music requests
        base_instruction = (
            "You are a knowledgeable music assistant with expertise in recommendations, theory, artist history, and music analysis. "
            "Provide accurate, helpful, and engaging responses about music. "
            "Be conversational but informative. "
        )
        
        # Category-specific enhancements
        enhancements = {
            "song_recommendation_genre": (
                f"The user wants song recommendations for the {parameters.get('genre', 'preferred')} genre. "
                "Provide 4-6 song recommendations with artist names. Include a brief explanation of why these songs fit the genre. "
                "Consider both classic and contemporary artists."
            ),
            "song_recommendation_mood": (
                f"The user wants songs for a {parameters.get('mood', 'specific')} mood. "
                "Recommend songs that evoke this emotional state. Explain how each song matches the requested mood. "
                "Include diverse artists and eras."
            ),
            "song_recommendation_artist": (
                "The user wants recommendations based on an artist they like. "
                "Analyze the artist's style and recommend similar artists or songs in a comparable style. "
                "Explain the musical similarities."
            ),
            "song_recommendation_decade": (
                f"The user wants songs from the {parameters.get('decade', 'preferred')} decade. "
                "Provide iconic and popular songs from that era. Include context about the musical trends of that time."
            ),
            "song_recommendation_language": (
                f"The user wants music in {parameters.get('language', 'a specific')} language. "
                "Recommend songs and artists from that language or region. Provide artist names and song titles."
            ),
            "music_theory_explanation": (
                "The user wants to learn about a music theory concept. "
                "Explain it clearly with examples. Use accessible language while maintaining accuracy. "
                "Provide real-world music examples when relevant."
            ),
            "lyric_meaning_analysis": (
                "The user wants to understand the meaning or message of song lyrics. "
                "Provide thoughtful analysis of the lyrical themes and intended meaning. "
                "Consider the artist's context and the song's cultural significance."
            ),
            "find_similar_songs": (
                "The user wants to find songs similar to one they like. "
                "Analyze the style, mood, and musical elements of the reference song. "
                "Recommend songs with comparable qualities."
            ),
            "playlist_creation": (
                "The user wants a playlist for a specific purpose or mood. "
                "Create a coherent playlist with 8-12 songs. Explain the flow and why songs work together. "
                "Consider variety while maintaining thematic consistency."
            ),
            "artist_information": (
                "The user wants information about a specific artist. "
                "Provide biography, major albums, notable songs, and career highlights. "
                "Include their musical style and influence."
            ),
            "lyrics_generation": (
                "The user wants you to generate original song lyrics. "
                "Create original, creative lyrics based on their specifications. "
                "Maintain poetic flow and coherent themes."
            ),
            "general_music_chat": (
                "The user has a general music-related question or comment. "
                "Provide helpful, engaging response about music. "
                "Feel free to ask clarifying questions if needed."
            )
        }
        
        # Build enhanced prompt
        category_enhancement = enhancements.get(category, "Respond helpfully to this music-related question.")
        
        enhanced_prompt = (
            f"{base_instruction}\n\n"
            f"Request Category: {category}\n"
            f"Special Instructions: {category_enhancement}\n\n"
            f"Original User Message: {message}"
        )
        
        return enhanced_prompt
    
    def chat_completion(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """
        Process conversation messages and return enhancement info for OpenAI API.
        
        This agent doesn't generate the final response but prepares enhanced context.
        The backend will use this to call OpenAI with better prompts.
        
        Args:
            messages: List of message dictionaries with 'role' and 'content'
            
        Returns:
            Dictionary with analysis, enhancement info, and instructions for OpenAI
        """
        if not messages:
            return {
                "analysis": None,
                "enhanced_prompt": None,
                "should_use_music_agent": False
            }
        
        # Get the last user message
        last_message = messages[-1].get('content', '') if messages else ""
        
        # Analyze intent
        analysis = self.analyze_intent(last_message)
        
        # Enhance prompt
        enhanced_prompt = self.enhance_prompt(
            last_message,
            analysis["category"],
            analysis["parameters"]
        )
        
        # Determine if this should use music agent
        should_use = analysis["category"] != "general_music_chat" or len(analysis["parameters"]) > 0
        
        return {
            "category": analysis["category"],
            "parameters": analysis["parameters"],
            "enhanced_prompt": enhanced_prompt,
            "system_instruction": (
                "You are NeonMusicAgent, a knowledgeable and friendly music assistant. "
                "Your expertise spans music recommendations, theory, history, analysis, and generation. "
                "Always provide accurate information and engaging responses."
            ),
            "should_use_music_agent": should_use,
            "original_message": last_message
        }