from harbor.agents.terminus_2.terminus_2 import Terminus2, Terminus2Options
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from custom_agent.prompt_manager import PromptManager

from typing import override
from pathlib import Path
from pydantic import Field, AliasChoices
import shlex


class MyAgentOptions(Terminus2Options):
    prompt_technique: str = Field(
        default = "zero_shot",
        description = "Prompting technique I choose to use",
    )

class MyAgent(Terminus2):
    options_model = MyAgentOptions
    options: MyAgentOptions

    @override
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.prompt_manager = PromptManager(
            technique = self.options.prompt_technique
        )

    @override # overriding this from terminus2 to get my prompt templates
    def _get_prompt_template_path(self) -> Path: 
        return (
            Path(__file__).parent
            / "prompt"
            / "templates"
            / f"{self.options.prompt_technique}.txt"
        )

    async def _get_prompt_variables(self, environment) -> dict:
        variables = {}
        additional_directory = "/app/additional"

        for variable in self.prompt_manager.required_variables():
            content_path = f"{additional_directory}/{variable}.md"

            result = await environment.exec(
                f"cat {shlex.quote(content_path)}",
                timeout_sec=10,
            )
            content = (
                result.stdout
                if result.return_code == 0
                else "" # can raise an error if better idk
            )

            variables[variable] = content

        await environment.exec( # I delete it because models look into it
            f"rm -rf {shlex.quote(additional_directory)}",
            timeout_sec = 10
        )

        return variables

    @override # I want to modify the prompt template before it catches it with its base templates.
    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        variables = await self._get_prompt_variables(environment)
        # this modifies it so when run formats it it uses my template, it works
        self._prompt_template = self.prompt_manager.build_partial_prompt(**variables)

        await super().run(instruction, environment, context)