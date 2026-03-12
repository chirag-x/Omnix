import json
from loguru import logger
from ai.brain_manager import BrainManager


class TaskPlanner:

    def __init__(self):

        logger.info("Initializing Task Planner")
        self.brain = BrainManager()

    # ------------------------------------------------
    # Create full plan
    # ------------------------------------------------
    def create_plan(self, command, context=None):

        system_context = None
        vision_context = None
        ui_elements = None
        known_patterns = None

        if context:
            system_context = context.get("system")
            vision_context = context.get("vision")
            ui_elements = context.get("ui_elements")
            known_patterns = context.get("known_patterns")

        prompt = f"""
            You are the planning brain of an AI desktop assistant called Omnix.

            Your task is to convert the user's command into a sequence of executable actions.

            You must analyze:
            - system context
            - objects visible on screen
            - UI elements detected on screen
            - known UI patterns

            SYSTEM CONTEXT:
            {system_context}

            VISION DATA:
            {vision_context}

            UI ELEMENTS:
            {ui_elements}

            KNOWN UI PATTERNS:
            {known_patterns}

            IMPORTANT RULES:

            1. Return ONLY valid JSON.
            2. Do NOT include markdown.
            3. Do NOT explain anything.
            4. Output must be a JSON list.

            Available skills:

            open_app(app)
            type_text(text)
            press_key(key)
            click_ui(text)
            click_mouse(x,y)
            scroll_page(direction,amount)
            close_app()
            double_click(x,y)
            right_click(x,y)
            hotkey(keys)
            drag_mouse(x1,y1,x2,y2)

            Planning guidelines:

            - If a search bar exists → click it before typing
            - Use click_ui when visible UI text exists
            - Use type_text only after selecting an input field
            - Use press_key enter after typing search queries
            - Prefer UI interaction over blind typing
            - If results extend below screen use scroll_page
            - If a vertical list exists treat it as search results

            Return JSON like this:

            [
            {{
            "skill": "open_app",
            "parameters": {{"app": "chrome"}}
            }}
            ]

            User command:
            {command}
            """

        try:

            response = self.brain.ask(prompt, context)

            if not response:
                return []

            # Clean response
            response = response.strip()

            start = response.find("[")
            end = response.rfind("]")

            if start == -1 or end == -1:
                logger.warning("Planner returned invalid JSON")
                return []

            json_text = response[start:end + 1]

            plan = json.loads(json_text)

            if not isinstance(plan, list):
                return []

            return plan

        except Exception as e:

            logger.error(f"Task planning failed: {e}")
            return []

    # ------------------------------------------------
    # Next action for agent loop
    # ------------------------------------------------
    def next_action(self, goal, context):

        system_context = context.get("system")
        ui_elements = context.get("ui_elements")
        known_patterns = context.get("known_patterns")

        prompt = f"""
            You are Omnix, a goal-driven desktop AI agent.

            Goal:
            {goal}

            System state:
            {system_context}

            Visible UI elements:
            {ui_elements}

            Known UI patterns:
            {known_patterns}

            Previous action:
            {context.get("last_action")}

            Previous result:
            {context.get("last_result")}

            Return ONLY JSON:

            {{
            "skill": "skill_name",
            "parameters": {{}}
            }}
            """

        try:

            response = self.brain.ask(prompt, context)

            if not response:
                return None

            response = response.strip()

            start = response.find("{")
            end = response.rfind("}")

            if start == -1 or end == -1:
                return None

            action = json.loads(response[start:end + 1])

            return action

        except Exception as e:

            logger.error(f"Next action planning failed: {e}")
            return None
