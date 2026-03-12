from system.keyboard_mouse_controller import KeyboardMouseController
from loguru import logger


class CloseAppSkill:

    name = "close_app"

    def run(self, params):

        try:

            logger.info("Closing active application")

            KeyboardMouseController.hotkey("alt", "f4")

            return "success"

        except Exception as e:

            logger.error(e)
            return "error"