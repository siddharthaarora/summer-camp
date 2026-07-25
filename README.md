# Summer Camp

Projects and activities for summer camp. Each folder is a self-contained activity with its own instructions.

## Projects

| Project | What it is | Time |
|---|---|---|
| [trick-the-ai/](trick-the-ai/) | Campers try to talk a chatbot into leaking a secret password, then open the code and find the defenses were a hand-written list. Runs offline in a browser. | 60–75 min |
| [guardbot-live/](guardbot-live/) | The follow-up: same game against a real AI assistant on the facilitator's projected screen. Campers find the hole in the guardrail, then patch it and watch the bot get useless. Needs a projector and internet. | 35–55 min |
| [agent-lab/](agent-lab/) | High school track. Build an AI agent from scratch in Python — write the tool-calling loop by hand, give it real tools, then break it with prompt injection and harden it. Needs an API key. | ~3 hrs |

### Tracks

`trick-the-ai` and `guardbot-live` are the middle school track — no code required, run in a browser.
`agent-lab` is the high school track — Python, an API key, and a half day.

## Adding a project

One folder per activity, containing:

- `README.md` — what it is, how long it takes, what you need, how to run it
- a facilitator guide if the activity needs solutions or discussion prompts
- the activity files themselves

Keep activities offline-first where possible. Camp wifi is not a dependency you want.
