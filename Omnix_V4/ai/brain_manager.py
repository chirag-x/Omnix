import os
import requests
from loguru import logger
from dotenv import load_dotenv

load_dotenv()


class BrainManager:

    def __init__(self):
        logger.info("Initializing AI Brain Manager")

        self.api_key = os.getenv("OPENROUTER_API_KEY")
        self.model = os.getenv("OPENROUTER_MODEL", "deepseek/deepseek-r1:free")

        self.url = "https://openrouter.ai/api/v1/chat/completions"

        if not self.api_key:
            raise ValueError("OPENROUTER_API_KEY missing in .env file")

    def ask(self, message, context=None):

        try:

            messages = []

            # Convert context to string if provided
            if context:
                context_text = f"System context:\n{context}"
                messages.append({
                    "role": "system",
                    "content": context_text
                })

            messages.append({
                "role": "user",
                "content": str(message)
            })

            response = requests.post(
                self.url,
                headers={
                    "Authorization": f"Bearer {self.api_key}",
                    "HTTP-Referer": "http://localhost",
                    "X-Title": "Omnix AI Assistant",
                    "Content-Type": "application/json"
                },
                json={
                    "model": self.model,
                    "messages": messages,
                    "max_tokens": 800,
                    "temperature": 0.3
                },
                timeout=30
            )

            data = response.json()

            # Debug logging
            logger.debug(f"OpenRouter raw response: {data}")

            if "choices" not in data:
                logger.error(f"Invalid AI response: {data}")
                return None

            return data["choices"][0]["message"]["content"]

        except Exception as e:
            logger.error(f"AI request failed: {e}")
            return None

    def generate_plan(self, command, context=None):

        logger.info("AI Brain generating execution plan")

        system_prompt = """
    You are the brain of an AI computer assistant called Omnix.

    Convert the user request into a step-by-step JSON plan.

    Available tools:
    - open_app (app)
    - type_text (text)
    - press_key (key)

    Return ONLY valid JSON list.

    Example:

    User request:
    open chrome and search python tutorials

    Output:
    [
    {"tool":"open_app","app":"chrome"},
    {"tool":"type_text","text":"python tutorials"},
    {"tool":"press_key","key":"enter"}
    ]
    """

        prompt = f"""
    User request:
    {command}
    """

        response = self.ask(prompt, system_prompt)

        if not response:
            return None

        try:
            import json
            return json.loads(response)
        except Exception:
            logger.error("Failed to parse AI plan")
            return None
