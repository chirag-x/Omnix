from loguru import logger
from vision.element_locator import ElementLocator
from vision.vision_controller import VisionController


class ClickUISkill:

    name = "click_ui"

    def __init__(self, vision_manager=None, screen_observer=None):

        self.vision_manager = vision_manager
        self.screen_observer = screen_observer

        if vision_manager:
            self.locator = ElementLocator(vision_manager)
        else:
            self.locator = None

        if screen_observer:
            self.controller = VisionController(screen_observer)
        else:
            self.controller = None

    def run(self, params):

        if not self.controller:
            logger.error("ClickUISkill missing VisionController")
            return "error"

        params = params

        x = params.get("x")
        y = params.get("y")

        if x is None or y is None:
            logger.warning("click_ui called without coordinates")
            return "error"

        logger.info(f"Clicking UI at ({x},{y})")

        self.controller.click(x, y)

        return "success"
