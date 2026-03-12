from loguru import logger
from memory.memory_manager import MemoryManager


class ConversationManager:

    def __init__(self):

        logger.info("Initializing Conversation Manager")

        self.memory = MemoryManager()
        self.history = []

    def add_user_message(self, message):

        logger.info(f"User: {message}")

        self.history.append(("user", message))

        # store important memory
        if len(message) > 20:
            self.memory.add_memory(message)


    def add_assistant_message(self, message):

        logger.info(f"Omnix: {message}")

        self.history.append(("assistant", message))

    def get_history(self, limit=10):

        return self.history[-limit:]