# OP-AI-CHATBOT - CLI

A lightweight CLI-based AI chatbot using Google Gemini API with custom prompt handling and conversation memory.

## Features

- 🤖 **Direct Gemini API Integration** - No external LLM frameworks, uses Google's Gemini API directly
- 💬 **Conversation Memory** - Maintains context across multiple messages
- 🎯 **Custom Prompts** - Set and modify system prompts on the fly
- 💾 **Conversation Persistence** - Save and load conversation history
- 🖥️ **Simple CLI Interface** - Clean, easy-to-use command-line interface

## Prerequisites

- Python 3.7 or higher
- Google Gemini API key ([Get one here](https://makersuite.google.com/app/apikey))

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Configuration

Set your Gemini API key as an environment variable:

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
```

**Windows (Command Prompt):**
```cmd
set GEMINI_API_KEY=your-api-key-here
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY="your-api-key-here"
```

Alternatively, you can enter the API key when prompted when running the chatbot.

## Usage

Run the chatbot:
```bash
python chatbot.py
```

### Commands

- `/help` - Show help message
- `/clear` - Clear conversation memory
- `/save [file]` - Save conversation to file (default: `conversation_history.json`)
- `/load [file]` - Load conversation from file (default: `conversation_history.json`)
- `/prompt <text>` - Set custom system prompt
- `/exit` or `/quit` - Exit the chatbot

### Example Session

```
You: Hello! What can you help me with?
AI: Hello! I'm here to help you with a wide variety of tasks...

You: /prompt You are a Python programming expert. Provide code examples when relevant.
System prompt updated: You are a Python programming expert. Provide code...

You: How do I read a file in Python?
AI: Here are several ways to read a file in Python...

You: /save my_conversation.json
Conversation saved to my_conversation.json

You: /exit
Goodbye!
```

## Project Structure

```
OP-AI-ChatBot/
├── chatbot.py          # Main chatbot script
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

## How It Works

1. **ConversationMemory Class**: Manages conversation history with configurable memory limits
2. **GeminiChatbot Class**: Handles API communication, prompt management, and response generation
3. **CLI Interface**: Provides an interactive command-line interface with command support

## Customization

### Changing the Model

Edit the `model_name` parameter in `GeminiChatbot.__init__()`:
```python
chatbot = GeminiChatbot(api_key=api_key, model_name="gemini-1.5-flash")
```

### Adjusting Memory Limit

Modify the `max_history` parameter:
```python
self.memory = ConversationMemory(max_history=100)
```

### Modifying Generation Parameters

Edit the `generation_config` in the `chat()` method to adjust:
- `temperature`: Controls randomness (0.0-1.0)
- `top_p`: Nucleus sampling parameter
- `top_k`: Top-k sampling parameter
- `max_output_tokens`: Maximum response length

## License

This project is open source and available for personal and educational use.

## Notes

- The chatbot maintains conversation context automatically
- Conversation history is stored in memory by default
- Use `/save` to persist conversations to disk
- API key is required for the chatbot to function

