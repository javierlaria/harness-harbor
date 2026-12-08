from pathlib import Path
from custom_agent.prompt.template import PromptTemplate

class PromptManager:
    def __init__(self, technique: str, prompt_template_path: str = "custom_agent/prompt/templates") -> None:
        self.prompt_template_path = Path(prompt_template_path)
        self.technique = technique

        self.template = PromptTemplate(self.prompt_template_path / f"{technique}.txt")
    
    def required_variables(self) -> set[str]:
        return self.template.required_variables

    def build_partial_prompt(self, **kwargs) -> str:
        return self.template.format_partially(**kwargs)