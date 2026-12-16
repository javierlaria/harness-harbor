from pathlib import Path
from string import Formatter

BASIC_REQUIRED_INFO = "custom_agent/prompt/terminus2_basic.txt"

TERMINUS2_VARIABLES = {
    "instruction",
    "terminal_state"
}


class PartialFormat(dict):
    def __missing__(self, key):
        return "{" + key + "}"

class PromptTemplate:
    def __init__(self, prompt_template_path: str) -> None:
        self.template_path = Path(prompt_template_path)

        self.basic_info = Path(BASIC_REQUIRED_INFO).read_text()
        self.technique_info = self.template_path.read_text()

        self.required_variables = self._extract_variables()

    def _extract_variables(self) -> set[str]:
        return {
            field_name for _, field_name, _, _ in Formatter().parse(self.technique_info)
            if field_name is not None
        } - TERMINUS2_VARIABLES

    def format_partially(self, **kwargs) -> str:
        unknown = set(kwargs) - self.required_variables

        if unknown:
            raise ValueError(f"PromptTemplate:  Unknown template format variables: {unknown}")
        
        formatted_technique = self.technique_info.format_map(PartialFormat(kwargs))

        self.template = (
            self.basic_info.rstrip()
            + "\n\n" + 
            formatted_technique.lstrip()
        )

        return self.template