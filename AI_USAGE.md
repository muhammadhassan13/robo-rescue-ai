# AI usage

## Tool

- Claude (Anthropic), in chat, reviewed an earlier prototype and generated the current code and draft documents.
- Google Gemini, in chat, used for idea formation, requirements listing, and improvisation.

## Representative prompts

- "Find out all the loopholes and shortcomings of this code, then give improved code."
- "We should add the most we can from the coursework."
- "Write me the entire code for this problem now, file name and code, maintaining a clean directory."
- "Fix all the flaws in the entire codebase."
- "This repository follows a pre-defined directory structure. Changes are added strictly one file per commit, alternating turns between contributors (main branch), pulling the latest changes before each new commit to maintain a clean history."

## Problems found in the earlier prototype

- More than one chargers were never needed, energy rules differed between planner and simulator, and bad maps were accepted.
- python -m backend.server was initially exited with zero output (leaving 127.0.0.1 refusing to connect) before I got it running.

## Validation done by the AI

Unit tests, server requests on generated maps, a JavaScript syntax check and benchmarks.

## Validation done by the team

- Tried placing the "wall" obstacle around the agent in each direction (it was prevented since it blocks all possible paths)
- Tested all algorithms on maximum possible grid setup
- Placed more obstacles than available energy to see if the agent would succeed
- Put start and goal tiles side by side to see how the agent would react
