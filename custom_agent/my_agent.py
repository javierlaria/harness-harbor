from harbor.agents.terminus_2.terminus_2 import Terminus2, Terminus2Options
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from custom_agent.prompt_manager import PromptManager

from typing import override
from pathlib import Path
from pydantic import Field, AliasChoices
import shlex

class MyAgentOptions(Terminus2Options):
    max_turns: int | None = Field(
        default=None,
        validation_alias=AliasChoices("max_turns", "episodes", "max_episodes"),
        description="Maximum agent turns. Omit for no practical limit.",
    )

    prompt_technique: str = Field(
        default = "zero_shot",
        description = "Prompting technique I choose to use",
    )

    examples_path: str = Field(
        default = "/app/examples.md",
        description = "The path inside the docker image to the examples for the prompt.",
    )

    use_examples: bool = Field(
        default = True,
        description = "If I want to use task examples, required for few_shot.",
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

        if "examples" in self.prompt_manager.required_variables() and self.options.use_examples:
            result = await environment.exec(
                f"cat {shlex.quote(self.options.examples_path)}",
                timeout_sec=10,
            )
            examples = (
                result.stdout
                if result.return_code == 0
                else "" # can raise an error if better idk
            )
            variables["examples"] = examples
        
        await environment.exec( # I delete it because models look into it
            f"rm {shlex.quote(self.options.examples_path)}",
            timeout_sec = 10
        )

        return variables

    @override # I want to modify the prompt template before it catches it with its base templates.
    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        variables = await self._get_prompt_variables(environment)
        # this modifies it so when run formats it it uses my template, it works
        self._prompt_template = self.prompt_manager.build_partial_prompt(**variables)

        await super().run(instruction, environment, context)