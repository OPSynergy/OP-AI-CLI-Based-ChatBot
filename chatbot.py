#!/usr/bin/env python3
"""
OP-AI-CHATBOT: Lightweight CLI-based AI Chatbot using Google Gemini API
Features:
- Custom prompt handling
- Conversation memory
- No external LLM frameworks (direct API usage)
"""

import os
import sys
import json
from typing import List, Dict, Optional
from datetime import datetime

try:
    import google.generativeai as genai
except ImportError:
    print("Error: google-generativeai package not found.")
    print("Please install it using: pip install google-generativeai")
    sys.exit(1)

# Hardcoded Gemini API key (requested). You can override by passing a key to
# GeminiChatbot(api_key=...) if needed.
API_KEY = ""

# Preferred Gemini models to try (in order) if no model_name is explicitly given.
# These are common model names that work with the Gemini API
PREFERRED_MODELS = [
    "gemini-pro",
    "gemini-1.5-flash",
    "gemini-1.5-flash-latest",
    "gemini-1.0-pro",
    "gemini-1.0-pro-latest",
    "gemini-1.5-pro",
    "gemini-1.5-pro-latest",
]


class ConversationMemory:
    """Manages conversation history and context."""
    
    def __init__(self, max_history: int = 50):
        """
        Initialize conversation memory.
        
        Args:
            max_history: Maximum number of messages to keep in memory
        """
        self.history: List[Dict[str, str]] = []
        self.max_history = max_history
    
    def add_message(self, role: str, content: str):
        """
        Add a message to conversation history.
        
        Args:
            role: 'user' or 'model'
            content: Message content
        """
        self.history.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
        
        # Keep only the most recent messages
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
    
    def get_history(self) -> List[Dict[str, str]]:
        """Get conversation history."""
        return self.history.copy()
    
    def clear(self):
        """Clear conversation history."""
        self.history = []
    
    def save_to_file(self, filepath: str):
        """Save conversation history to a JSON file."""
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.history, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving conversation: {e}")
    
    def load_from_file(self, filepath: str):
        """Load conversation history from a JSON file."""
        try:
            if os.path.exists(filepath):
                with open(filepath, 'r', encoding='utf-8') as f:
                    self.history = json.load(f)
        except Exception as e:
            print(f"Error loading conversation: {e}")


class GeminiChatbot:
    """CLI-based chatbot using Google Gemini API."""
    
    def __init__(self, api_key: Optional[str] = None, model_name: Optional[str] = None):
        """
        Initialize the chatbot.
        
        Args:
            api_key: Google Gemini API key (if None, will try to get from env)
            model_name: Name of the Gemini model to use
        """
        # Get API key from parameter or fallback to hardcoded default
        self.api_key = api_key or API_KEY
        if not self.api_key:
            raise ValueError(
                "API key not provided. Set GEMINI_API_KEY environment variable "
                "or pass it as a parameter."
            )
        
        # Configure Gemini API
        genai.configure(api_key=self.api_key)

        # Resolve a working model name (avoids 404 model-not-found errors)
        self.model_name = self._resolve_model_name(model_name)
        
        # Try to create the model, with fallback if it fails
        try:
            self.model = genai.GenerativeModel(self.model_name)
        except Exception as e:
            # If the resolved model fails, try other models
            print(f"Warning: Model '{self.model_name}' failed: {e}", file=sys.stderr)
            print("Trying alternative models...", file=sys.stderr)
            
            # Try each preferred model until one works
            model_created = False
            for alt_model in PREFERRED_MODELS:
                if alt_model == self.model_name:
                    continue  # Skip the one we already tried
                try:
                    self.model = genai.GenerativeModel(alt_model)
                    self.model_name = alt_model
                    print(f"Successfully initialized with model: {alt_model}", file=sys.stderr)
                    model_created = True
                    break
                except Exception:
                    continue
            
            if not model_created:
                raise RuntimeError(
                    f"Could not initialize any Gemini model. Tried: {self.model_name}, {', '.join(PREFERRED_MODELS[:3])}. "
                    f"Please check your API key and ensure you have access to Gemini models."
                )
        
        # Initialize conversation memory
        self.memory = ConversationMemory()
        
        # Custom system prompt (can be modified)
        self.system_prompt = (
            "You are a helpful, friendly, and knowledgeable AI assistant. "
            "Provide clear, concise, and accurate responses. "
            "Be conversational and engaging."
        )
    
    def set_system_prompt(self, prompt: str):
        """Set a custom system prompt."""
        self.system_prompt = prompt
        print(f"System prompt updated: {prompt[:50]}...")
    
    def chat(self, user_input: str) -> str:
        """
        Process user input and return AI response.
        
        Args:
            user_input: User's message
            
        Returns:
            AI's response
        """
        if not user_input.strip():
            return "Please provide a non-empty message."
        
        # Add user message to history
        self.memory.add_message('user', user_input)
        
        try:
            # Build conversation context
            conversation_context = self._build_context()
            
            # Generate response using Gemini API
            response = self.model.generate_content(
                conversation_context,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.8,
                    top_k=40,
                    max_output_tokens=2048,
                )
            )
            
            # Extract response text
            ai_response = response.text if response.text else "I'm sorry, I couldn't generate a response."
            
            # Add AI response to history
            self.memory.add_message('model', ai_response)
            
            return ai_response
            
        except Exception as e:
            error_msg = f"Error generating response: {str(e)}"
            print(f"\n{error_msg}", file=sys.stderr)
            return error_msg
    
    def _build_context(self) -> str:
        """Build conversation context from history and system prompt."""
        context_parts = [self.system_prompt]
        
        # Add conversation history
        for msg in self.memory.get_history():
            role_label = "User" if msg['role'] == 'user' else "Assistant"
            context_parts.append(f"{role_label}: {msg['content']}")
        
        return "\n\n".join(context_parts)
    
    def clear_memory(self):
        """Clear conversation memory."""
        self.memory.clear()
        print("Conversation memory cleared.")
    
    def save_conversation(self, filepath: str = "conversation_history.json"):
        """Save conversation to file."""
        self.memory.save_to_file(filepath)
        print(f"Conversation saved to {filepath}")
    
    def load_conversation(self, filepath: str = "conversation_history.json"):
        """Load conversation from file."""
        self.memory.load_from_file(filepath)
        print(f"Conversation loaded from {filepath}")

    def _resolve_model_name(self, requested: Optional[str]) -> str:
        """
        Resolve a valid model name that supports generateContent.
        Tries:
        1) An explicitly requested model_name (if provided)
        2) List available models and find one that supports generateContent
        3) Fall back to trying models one by one until one works
        """
        # If user explicitly passed a model, trust it (still may error if invalid)
        if requested:
            return requested

        # Try to list available models
        try:
            available_models = list(genai.list_models())
            
            # Build a lookup of models that support generateContent
            valid_models = {}
            for m in available_models:
                model_name = m.name.split("/")[-1] if "/" in m.name else m.name
                # Check if model supports generateContent
                if hasattr(m, "supported_generation_methods"):
                    if "generateContent" in m.supported_generation_methods:
                        valid_models[model_name] = m
                # Also check for the method in other attributes
                elif hasattr(m, "supported_methods"):
                    if "generateContent" in m.supported_methods:
                        valid_models[model_name] = m
            
            # Try preferred models first
            for candidate in PREFERRED_MODELS:
                if candidate in valid_models:
                    return candidate
            
            # If we found any valid models, use the first one
            if valid_models:
                first_valid = list(valid_models.keys())[0]
                print(f"Using available model: {first_valid}", file=sys.stderr)
                return first_valid
                
        except Exception as e:
            # If listing fails, we'll try direct model creation as fallback
            print(f"Warning: could not list models: {e}", file=sys.stderr)
        
        # Fallback: try models one by one by attempting to create them
        print("Attempting to find a working model...", file=sys.stderr)
        for candidate in PREFERRED_MODELS:
            try:
                # Try to create the model to see if it exists
                test_model = genai.GenerativeModel(candidate)
                # If successful, return this model name
                print(f"Found working model: {candidate}", file=sys.stderr)
                return candidate
            except Exception:
                # This model doesn't work, try the next one
                continue
        
        # Last resort: return the first preferred model and let the API error be clearer
        print(f"Warning: Could not verify model availability. Using default: {PREFERRED_MODELS[0]}", file=sys.stderr)
        return PREFERRED_MODELS[0]


def print_help():
    """Print help message."""
    help_text = """
Available commands:
  /help          - Show this help message
  /clear         - Clear conversation memory
  /save [file]   - Save conversation to file (default: conversation_history.json)
  /load [file]   - Load conversation from file (default: conversation_history.json)
  /prompt <text> - Set custom system prompt
  /exit or /quit - Exit the chatbot
  
Just type your message to chat with the AI!
"""
    print(help_text)


def main():
    """Main CLI loop."""
    print("=" * 60)
    print("OP-AI-CHATBOT - CLI Interface")
    print("=" * 60)
    print("\nType '/help' for available commands.")
    print("Type '/exit' or '/quit' to exit.\n")
    
    # Use hardcoded API key by default
    api_key = API_KEY
    
    # Initialize chatbot
    try:
        chatbot = GeminiChatbot(api_key=api_key)
        print("Chatbot initialized successfully!\n")
    except Exception as e:
        print(f"Error initializing chatbot: {e}")
        sys.exit(1)
    
    # Main conversation loop
    while True:
        try:
            # Get user input
            user_input = input("You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.startswith('/'):
                command = user_input.split()[0].lower()
                
                if command in ['/exit', '/quit']:
                    print("\nGoodbye!")
                    break
                
                elif command == '/help':
                    print_help()
                
                elif command == '/clear':
                    chatbot.clear_memory()
                
                elif command == '/save':
                    parts = user_input.split(maxsplit=1)
                    filepath = parts[1] if len(parts) > 1 else "conversation_history.json"
                    chatbot.save_conversation(filepath)
                
                elif command == '/load':
                    parts = user_input.split(maxsplit=1)
                    filepath = parts[1] if len(parts) > 1 else "conversation_history.json"
                    chatbot.load_conversation(filepath)
                
                elif command == '/prompt':
                    parts = user_input.split(maxsplit=1)
                    if len(parts) > 1:
                        chatbot.set_system_prompt(parts[1])
                    else:
                        print("Usage: /prompt <your custom prompt text>")
                
                else:
                    print(f"Unknown command: {command}. Type '/help' for available commands.")
                
                continue
            
            # Process regular chat message
            print("\nAI: ", end="", flush=True)
            response = chatbot.chat(user_input)
            print(response)
            print()  # Empty line for readability
            
        except KeyboardInterrupt:
            print("\n\nInterrupted. Type '/exit' to quit or continue chatting.")
        except EOFError:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()

