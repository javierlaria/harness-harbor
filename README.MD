## Info
Check the .env variables

Use several OpenRouter keys for more daily calls

Will design more tasks

## Setup

Ubuntu 24.04 with WSL2, harbor 0.28, python 3.12

# Explanation

I want to use harbor to evaluate models in tasks, modifying the prompts based on a selected technique. Using Terminus 2 as the agent, I have the least overhead between the model and instructions. But it still modifies the prompt format and structure. So I implement a custom agent which overrides the get_prompt_template_path method from terminus 2 (subclassed) to load instead from the ones that I design. 

The actual prompts are 