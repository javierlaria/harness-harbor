## Remember
Check the .env variables

Use several OpenRouter keys for more daily calls

## Setup

Ubuntu 24.04 with WSL2, harbor 0.28, python 3.12, docker desktop

## Running

1. Setup your `.env` file with you Openrouter key

2. Run source `activate.sh` (for the venv) if you need the venv

3. Run `source run.sh`

4. Select what you want: agent, technique, model and task. Added a maximum turn limit to block the number of calls spent.

5. Wait

6. After the run, a job will be created by `harbor` in the jobs folder, which contains all the information about the task, test, run, artifacts, etc.

7. Run `harbor view jobs` to intialise a server on port 8080

8. All information about the jobs, trials, runs, artifacts, etc, is now viewable in the local server, port 8080. You can also run additional jobs here, although not with my custom setup.

### Explanation

I want to use harbor to evaluate models in tasks, modifying the prompts based on a selected technique. Using Terminus2 as the agent, I have the least overhead between the model and instructions. But it still modifies the prompt format and structure. So I implement my own mini system that overrides certain parts of Terminus2 and loads and parses my prompts.


#### Mini system

The mini system is composed of a prompt manager, a templater and a custom agent. 

The prompt manager is only there as an abstraction layer for the templates, at first I had imagined it more useful but it ended up as a left over. It is still used.

The templater is important, it loads my prompt technique templates, checks the required variables in the format and builds them. This exists so I can partially format any optional keys that I want to add, the only one currently important being 'examples' for the few_shot technique. The templater also adds the basic information the model needs to interact with the agent, verifier and framework, such as formatting, its keys, tools, skills, etc. The basic information already gives the model a lot to process so I might modify it to make it smaller (it is currently a reduced version of the one that terminus2 uses). 

The custom agent is a subclass of Terminus2, so that I do not have to wire everything myself. The agent itself is there to override the prompt template in the 'run' method with my own template. I also subclass the Terminus2options to pass my own additional options. This allows me to modify anything of the agent's environment at pleasure plus add any variable that I could require.

#### The environment

The docker file in the task allows harbor to build a container and then an image so the model can work. The base WORKDIR will be /app. Since I could not find a place to pass the examples.md and additional_instructions.md files as a the instruction.md file is passed without modifying the source code, or any place to override to add this functionality I instead saved them in the environment. Then when I load the environment I check for the format requirements and add it to the prompt if necessary. The file is then always deleted so the models do not use it or look into it further. The environment loads before the agent runs, so there is no issue there. 

#### Templates

Currently I have 4 templates: Chain of thought, Instruction based, Few shot and Zero shot. Each of them modify the way that the prompt is built. 

Adding a new template is as simple as writing a new text file in the same folder, giving it the format variables that you want (instruction and terminal_state are required to format a prompt correctly), and if any new format variables where added you must add the file with the same name as the new format variable to the tasks `/environment/additional` folder. If the agent finds nothing, it just adds empty space.

#### Tasks

1. `Hello-world`: Simple beginner's task to run, checks functionality and connectivity.

2. `Software-debugging`: Medium difficulty task. Requires error detection, requirement analysis and proper code writing.

3. `Grant-allocation`: Easy difficulty task. Requires regular terminal access and management plus simple reading skills.

4. `Light-summit`: Diffcult task. Requires managing constraints, reading multiple files and hard delivery requirements.

Each task has additional information in their respective folders.

#### Keys

Since im using openrouter's free daily calls, I set up different keys to have a larger number of daily calls (150). To set up additional keys (make sure they are from different accounts), save them in the env each with a name, and write the name in a variable in the `switch_key.sh` file, inside of the declaration of the OPENROUTER_API_KEYS array. It re-exports your selected key, it does not update the actual `.env` file.