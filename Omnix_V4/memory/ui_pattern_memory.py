from loguru import logger


class UIPatternMemory:

    def __init__(self):

        logger.info("Initializing UI Pattern Memory")

        self.patterns = {}

    def store_pattern(self, app_name, ui_elements):

        if not ui_elements:
            return

        if app_name not in self.patterns:
            self.patterns[app_name] = []

        self.patterns[app_name].append(ui_elements)

        logger.info(f"Stored UI pattern for {app_name}")

    def get_patterns(self, app_name):

        return self.patterns.get(app_name, [])

    def match_pattern(self, app_name, text):

        patterns = self.patterns.get(app_name, [])

        for pattern in patterns:

            for element in pattern:

                label = element.get("text", "").lower()

                if text.lower() in label:
                    return element

        return None