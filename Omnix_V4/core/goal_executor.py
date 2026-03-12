# Omnix V4 module

from loguru import logger
from skills.skill_manager import SkillManager
from core.retry_manager import RetryManager
from core.error_handler import ErrorHandler


class GoalExecutor:

    def __init__(self):

        logger.info("Initializing Goal Executor")

        self.skill_manager = SkillManager()
        self.retry_manager = RetryManager()
        self.error_handler = ErrorHandler()

    def execute_skill(self, step):

        try:

            result = self.skill_manager.execute_skill(step)

            if result == "error":

                if self.retry_manager.should_retry(step):

                    logger.warning("Retrying step")

                    return self.skill_manager.execute_skill(step)

                else:

                    logger.error("Step failed permanently")

                    return "error"

            return result

        except Exception as e:

            self.error_handler.handle(e, step)

            return "error"