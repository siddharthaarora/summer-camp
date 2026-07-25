# Summer Camp

Projects and activities for summer camp. Each folder is a self-contained activity with its own instructions.

## Projects

| Project | What it is | Time |
|---|---|---|
| [trick-the-ai/](trick-the-ai/) | Campers try to talk a chatbot into leaking a secret password, then open the code and find the defenses were a hand-written list. Runs offline in a browser. | 60–75 min |
| [guardbot-live/](guardbot-live/) | The follow-up: same game against a real AI assistant on the facilitator's projected screen. Campers find the hole in the guardrail, then patch it and watch the bot get useless. Needs a projector and internet. | 35–55 min |
| [drawing-telephone/](drawing-telephone/) | High school track. Two agents — one can see a picture, the other has the drawing tools. Students write the agents' prompts and compete on how close they get. Needs an API key. | ~3 hrs |
| [agent-lab/](agent-lab/) | Alternative high school track, drier: build the agent loop by hand in Python, then break it with prompt injection. Pick this only for a group that wants to write the plumbing. | ~3 hrs |

### Tracks

`trick-the-ai` and `guardbot-live` are the middle school track — no code required, run in a browser.
`drawing-telephone` is the high school track — Python, an API key, and a half day. Students write agent
prompts rather than plumbing, and compete. `agent-lab` is the drier alternative for a group that would
rather build the tool-calling loop themselves.

## Adding a project

One folder per activity, containing:

- `README.md` — what it is, how long it takes, what you need, how to run it
- a facilitator guide if the activity needs solutions or discussion prompts
- the activity files themselves

Keep activities offline-first where possible. Camp wifi is not a dependency you want.
