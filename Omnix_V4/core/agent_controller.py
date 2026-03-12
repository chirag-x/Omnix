import time
from loguru import logger

from core.task_planner import TaskPlanner
from core.agent_loop import AgentLoop
from core.goal_executor import GoalExecutor

from skills.skill_manager import SkillManager

from memory.memory_manager import MemoryManager
from context.context_manager import ContextManager

from automation.automation_engine import AutomationEngine


class AgentController:

    def __init__(self, vision_manager):

        logger.info("Initializing Agent Controller")

        self.planner = TaskPlanner()
        self.skills = SkillManager()
        self.memory = MemoryManager()
        self.context = ContextManager()
        self.vision = vision_manager

        # execution system
        self.executor = GoalExecutor()

        # main agent loop
        self.agent_loop = AgentLoop(
            self.planner,
            self.executor,
            self.vision,
            self.context
        )

        # automation engine
        self.automation = AutomationEngine(self)

    def process_command(self, command):

        logger.info(f"Processing command: {command}")

        if self.is_goal_command(command):

            logger.info("Goal-style command detected → starting agent loop")

            self.agent_loop.run_goal(command)

            return "Working on it."

        # simple command mode

        system_context = self.context.get_system_context()
        vision_data = self.vision.get_latest_analysis() or {}

        related_memory = self.memory.search_memory(command)

        logger.info(f"Related memory: {related_memory}")

        ui_elements = vision_data.get("ui_elements", [])

        combined_context = {
            "system": system_context,
            "vision": vision_data,
            "ui_elements": ui_elements,
            "memory": related_memory
        }

        plan = self.planner.create_plan(command, combined_context)

        logger.info(f"Plan generated: {plan}")

        if not plan:
            logger.warning("No plan generated")
            return "I couldn't figure out how to do that."

        self.execute_plan_with_feedback(command, plan)

        return "Task completed."

    def execute_plan_with_feedback(self, command, plan):

        step_count = 0
        max_steps = 6

        for step in plan:

            if step_count >= max_steps:
                logger.warning("Max steps reached, stopping execution")
                break

            step_count += 1

            skill = step.get("skill")

            logger.info(f"Executing step: {skill}")

            result = self.skills.execute_skill(step)

            logger.info(f"Skill result: {result}")

            time.sleep(1)

            system_context = self.context.get_system_context()
            vision_data = self.vision.get_latest_analysis() or {}

            ui_elements = vision_data.get("ui_elements", [])

            observation = {
                "system": system_context,
                "vision": vision_data,
                "ui_elements": ui_elements,
                "last_result": result
            }

            logger.debug(f"Agent observation: {observation}")

            if result == "error":

                logger.warning("Step failed → replanning")

                new_plan = self.planner.create_plan(command, observation)

                if new_plan:
                    logger.info(f"New plan generated: {new_plan}")
                    return self.execute_plan_with_feedback(command, new_plan)

        logger.info("Task execution completed")

    def is_goal_command(self, command):

        command = command.lower()

        goal_keywords = [
            "find",
            "research",
            "look for",
            "compare",
            "analyze",
            "download",
            "summarize"
        ]

        simple_commands = [
            "open",
            "start",
            "launch",
            "type",
            "press"
        ]

        if any(cmd in command for cmd in simple_commands):
            return False

        return any(word in command for word in goal_keywords)
