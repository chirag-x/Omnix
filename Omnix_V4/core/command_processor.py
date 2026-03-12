from loguru import logger


class CommandProcessor:

    def process(self, text):

        text = text.strip()

        if not text:
            return None

        text_lower = text.lower()

        if text_lower in ["exit", "quit", "shutdown"]:

            return {
                "type": "system",
                "command": "shutdown"
            }

        if text_lower.startswith("omnix"):

            text = text.replace("omnix", "").strip()

        return {
            "type": "goal",
            "command": text
        }