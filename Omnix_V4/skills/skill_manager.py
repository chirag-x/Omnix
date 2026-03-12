from loguru import logger
from skills.skill_loader import SkillLoader
from skills.skill_generator import SkillGenerator


class SkillManager:

    def __init__(self, dependencies=None):

        logger.info("Initializing Skill Manager")

        self.dependencies = dependencies or {}

        self.loader = SkillLoader(self.dependencies)

        self.skills = self.loader.load_skills()

        self.generator = SkillGenerator()

    def execute_skill(self, step):

        skill_name = step.get("skill")

        if not skill_name:
            logger.warning("No skill specified in step")
            return "error"

        if skill_name not in self.skills:

            logger.warning(f"No skill found for tool: {skill_name}")

            try:

                self.generator.create_skill(skill_name)

                self.skills = self.loader.load_skills()

                logger.info(f"Generated and loaded new skill: {skill_name}")

            except Exception as e:

                logger.error(f"Skill generation failed: {e}")
                return "error"

            return "error"

        skill = self.skills[skill_name]

        logger.info(f"Running skill: {skill_name}")

        params = step.get("parameters", {})

        result = skill.run(params)

        if result is None:
            return "success"

        return result
