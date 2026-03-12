from loguru import logger


class ScreenIntelligence:

    def __init__(self, vision_manager=None):

        logger.info("Initializing Screen Intelligence")

        self.vision = vision_manager

    def analyze(self, vision_data):

        objects = vision_data.get("objects", [])
        texts = vision_data.get("texts", [])

        ui_elements = []
        list_candidates = []

        for text in texts:

            label = text.get("text", "").lower()
            bbox = text.get("box", [])
            y = text.get("y")

            element_type = None

            if any(word in label for word in ["search", "search google", "find"]):
                element_type = "search_bar"

            elif any(word in label for word in ["type", "enter", "write", "message"]):
                element_type = "input_field"

            elif any(word in label for word in ["login", "sign in", "submit"]):
                element_type = "button"

            elif "menu" in label:
                element_type = "menu"

            # detect possible list items (search results, songs, menu items)
            if len(label) > 4:
                list_candidates.append({
                    "text": label,
                    "x": text.get("x"),
                    "y": y,
                    "bbox": bbox
                })

            if element_type:

                ui_elements.append({
                    "type": element_type,
                    "text": label,
                    "bbox": bbox,
                    "x": text.get("x"),
                    "y": text.get("y")
                })

        logger.info(f"UI elements inferred: {len(ui_elements)}")
        # detect vertical lists (search results / song lists)
        if len(list_candidates) >= 3:

            sorted_items = sorted(list_candidates, key=lambda e: e["y"])

            ui_elements.append({
                "type": "vertical_list",
                "items": sorted_items
            })

        return ui_elements

    def find_text_element(self, text):

        if not self.vision:
            return None

        analysis = self.vision.get_latest_analysis()

        if not analysis:
            return None

        texts = analysis.get("texts", [])

        for item in texts:

            content = item.get("text", "").lower()

            if text.lower() in content:
                return item

        return None

    def find_click_target(self, keywords):

        if not self.vision:
            return None

        analysis = self.vision.get_latest_analysis()

        if not analysis:
            return None

        texts = analysis.get("texts", [])

        for word in keywords:

            for item in texts:

                content = item.get("text", "").lower()

                if word.lower() in content:
                    return item

        return None

    def find_search_box(self):

        keywords = [
            "search",
            "search google",
            "type here",
            "find"
        ]

        return self.find_click_target(keywords)
