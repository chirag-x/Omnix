import time
from loguru import logger
from memory.behavior_memory import BehaviorMemory
from core.target_resolver import TargetResolver


class AgentLoop:

    def __init__(self, planner, executor, vision_manager, context_manager):

        self.planner = planner
        self.executor = executor
        self.vision = vision_manager
        self.context = context_manager

        self.behavior_memory = BehaviorMemory()
        self.target_resolver = TargetResolver(self.vision)

        self.running = False

    def run_goal(self, goal):

        logger.info(f"Agent goal started: {goal}")

        stored_plan = self.behavior_memory.recall(goal)

        if stored_plan:
            logger.info("Using stored behavior plan")
            return self.execute_plan(goal, stored_plan)

        logger.info("No stored behavior → planning")

        self.running = True
        step_count = 0
        max_steps = 12

        generated_plan = []
        last_action = None
        last_result = None

        screen = self.vision.get_latest_analysis() or {}

        while self.running and step_count < max_steps:

            step_count += 1

            system_context = self.context.get_system_context()

            combined_context = {
                "goal": goal,
                "system": system_context,
                "vision": screen,
                "ui_elements": screen.get("ui_elements", []),
                "known_patterns": self.vision.ui_memory.get_patterns(
                    system_context.get("active_window", "unknown")
                ),
                "step_count": step_count,
                "last_action": last_action,
                "last_result": last_result
            }

            action = self.planner.next_action(goal, combined_context)

            if not action:
                logger.info("Planner returned no action → goal complete")
                break

            logger.info(f"Executing action: {action}")

            last_action = action

            ui_elements = screen.get("ui_elements", [])

            resolved = self.target_resolver.resolve(action, ui_elements)

            if resolved:
                action = resolved

            result = self.executor.execute_skill(action)
            combined_context["last_action"] = action
            combined_context["last_result"] = result

            last_result = result

            logger.info(f"Execution result: {result}")

            if result == "error":
                logger.warning("Action failed → replanning")
                continue

            if result == "done":
                logger.info("Goal finished successfully")
                generated_plan.append(action)
                break

            new_screen = self.vision.get_latest_analysis() or {}

            if new_screen != screen:
                logger.debug("Screen updated after action")
                screen = new_screen
            else:
                logger.warning("Screen did not change after action")

            generated_plan.append(action)

            time.sleep(0.8)

        if generated_plan:
            logger.info("Storing successful behavior")
            self.behavior_memory.store(goal, generated_plan)

        logger.info("Agent loop finished")

    def execute_plan(self, goal, plan):

        logger.info(f"Executing stored plan for: {goal}")

        for step in plan:

            logger.info(f"Executing stored step: {step}")

            result = self.executor.execute_skill(step)

            if result == "error":

                logger.warning("Stored plan failed → abandoning")
                return

            time.sleep(1)

        logger.info("Stored behavior execution finished")
