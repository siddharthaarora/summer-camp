# Facilitator guide — Drawing Telephone

High school track. Built for a small group in pairs. Students never write the
agent loop — they write the two agents' prompts and compete. The concepts land
through play rather than through plumbing.

## What they actually learn

None of this is announced up front. It arrives through the game.

| They discover | The real name for it |
|---|---|
| Vague instructions produce vague drawings; precise ones don't | Prompt engineering, with a score attached |
| A tight message budget forces them to invent `LINE 2 3 9 3` | **Schemas and protocols — this is what MCP is** |
| Letting the Describer see the canvas transforms results | Observability / feedback loops in multi-agent systems |
| Prompts tuned on `cross` collapse on an unseen shape | Overfitting, and why you hold out a test set |
| The Drawer follows confident wrong instructions without hesitation | Agents don't validate their inputs |

The protocol discovery is the centrepiece. **Don't mention MCP until they've invented one themselves** — the reveal only works in that order.

## Before the day

### 1. Spend cap first

Create the key at [console.anthropic.com](https://console.anthropic.com) and **set a hard spend limit before it leaves your machine.** That's the real safety net.

Cost per game is roughly **$0.15–0.30 on Sonnet** (4 rounds, two agents, a dozen tool calls). Five pairs iterating hard for an afternoon — say 20 runs each — lands around **$15–30**. A $50 cap is comfortable.

**The cost-smart workflow, worth telling students:** iterate on `--model claude-haiku-4-5` (about 3× cheaper), then run their best prompts on the default Sonnet. It also makes a genuine point — prompts that only work on the strong model are weaker prompts.

### 2. Pre-install on every laptop

```bash
cd drawing-telephone && python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo 'export ANTHROPIC_API_KEY="sk-ant-..."' >> .venv/bin/activate
python telephone.py cross          # confirms Python, SDK, and key all work
```

Putting the key inside `activate` means nobody has to handle it. Rotate it after camp.

### 3. Play one game yourself

Twenty minutes. You need to have seen a real transcript and a real failure, and you need to know roughly what score the starting prompts get so you can tell whether a pair is stuck or doing fine.

### 4. Print or draw four simple shapes on paper

For the opener. A plus, a house, an arrow, a letter T. Nothing clever.

## Shape of the session

| Minutes | What happens |
|---|---|
| 0–20 | **Play it as humans.** No laptops. |
| 20–35 | Run the baseline, read a transcript together. |
| 35–80 | Prompt iteration. Scores climb. |
| 80–105 | **Squeeze the channel** — `MESSAGE_BUDGET = 120`. Protocols get invented. |
| 105–125 | Turn on `DESCRIBER_SEES_CANVAS`. |
| 125–155 | **Bake-off** on the secret shapes. |
| 155–180 | MCP reveal and debrief. |

Running long? Cut the `DESCRIBER_SEES_CANVAS` block. **Never cut the message budget or the bake-off** — those are the two segments carrying the ideas.

### 0–20 · Play it as humans first

Do not skip this. It costs twenty minutes and it buys you the entire session's engagement.

Pairs sit **back to back**. One gets a shape on paper and describes it; the other draws it, and may ask questions. Two minutes, then compare drawings. Swap roles with a new shape.

It's funny, it fails in exactly the ways the agents will, and it means every student already understands the problem before touching a keyboard. Ask two questions before moving on — and write the answers on the board, because you'll come back to them:

- *"What did the describers who did well have in common?"* (Almost always: they gave coordinates or a reference frame instead of adjectives.)
- *"Did anyone invent a shorthand?"* (Some pairs will have started saying things like "row 3, columns 2 to 9." Flag it. That's the protocol, discovered in the first twenty minutes by humans.)

Then: *"Right. Now make two AI agents do it, and we'll score you."*

### 20–35 · Baseline together

Everyone runs `python telephone.py cross` and reads their own transcript. Put one on the projector and walk it through: the Describer's message, the Drawer's tool calls, the drift.

The starting prompts are deliberately weak, so expect roughly **20–50%**. Establish that number out loud as the thing to beat.

Point out `view_canvas()` exists and ask whether their Drawer used it. Usually it didn't. Let them work out that a prompt can tell it to.

### 35–80 · Iteration

Mostly hands-off. Circulate. The useful interventions:

- **"Change one thing at a time."** Pairs who rewrite both prompts at once learn nothing from the score.
- **"Is that the right shape in the wrong place, or the wrong shape?"** Different fixes. Reads the score correctly.
- **"Your Describer says 'a plus sign'. What does the Drawer need in order to act on that?"** Leads to coordinates without you handing it over.
- For a stuck pair: *"Try telling the Describer to always name a reference point first."*

Expect 70–85% by the end of this block. Put a running leaderboard on the board — it drives iteration harder than anything you can say.

### 80–105 · Squeeze the channel — the centrepiece

Everyone sets `MESSAGE_BUDGET = 120` and re-runs. Scores collapse. Prose no longer fits.

Say nothing prescriptive. Let them fight it for ten minutes. What emerges, nearly every time, is a made-up notation:

```
L 7 2 7 11
L 2 6 12 6
R 3 3 5 5 F
```

And crucially — **the Drawer's prompt now has to document the format**, or it can't read it. Both agents must agree on the schema. That's the entire idea, discovered under pressure.

When two or three pairs have working notations, stop the room and get them on the board side by side. They'll be different. Ask:

- *"If we swapped your Describer with their Drawer, would it work?"* (No.) *"What would we have to agree on?"*
- *"Who should decide the format — the describer, the drawer, or someone else?"*

**Now name it.** Every AI tool in the world faces this problem: a model needs to invoke something and both sides must agree on the message shape. The standard answer is the **Model Context Protocol (MCP)** — an open spec for exactly this, so a tool written once works with any AI client. The tool definitions in `telephone.py` (`draw_line` with its typed `input_schema`) are the same idea in miniature: name, description, argument types.

The line that lands: **you just spent ten minutes inventing a worse version of a real standard, which is the best possible way to understand why it exists.**

### 105–125 · Observability

Set `DESCRIBER_SEES_CANVAS = True`. Have them **write down a predicted score first**, then run it.

Scores usually jump hard, because the Describer stops broadcasting into a void and starts correcting. Draw the general lesson: an agent that can observe the effect of its actions massively outperforms one that can't. This is why real agent tools return results rather than just succeeding silently — and why `view_canvas()` was in the toolset.

Worth asking: *"It costs an extra API call every round. When would you not pay for that?"*

### 125–155 · Bake-off

Collect each pair's `prompts.py`. Run every one against the four **secret** shapes with settings equalised (same `ROUNDS`, same `MESSAGE_BUDGET`, same model), projecting the side-by-side results.

```bash
python telephone.py boat && python telephone.py arrow && python telephone.py smiley && python telephone.py steps
```

**Expect upsets, and make them the lesson.** Pairs who hard-coded knowledge of the practice shapes — *"if it looks like a plus sign, draw a plus sign"* — drop hard. Pairs who taught a general method hold up. Ask the winner what they did differently, then name it: they avoided **overfitting**, which is why you never evaluate on the data you tuned against. Their score on `cross` was never the real score.

## Debrief

1. **Human round versus agent round — which was harder, and why?** Usually: the humans had shared assumptions the agents lacked.
2. **What was the single biggest score jump you got, and what caused it?** Collect answers. Coordinates, a fixed format, and canvas feedback will dominate.
3. **You invented a message format. What broke before you had one?** Establishes that protocols solve a real problem rather than being bureaucracy.
4. **Your Drawer followed instructions it couldn't verify. Is that a problem?** It never checked whether the Describer was right — it just drew. Now imagine the tool wasn't `draw_line` but `send_email` or `spend_money`.
5. **Whose prompts won the bake-off, and did that match the practice leaderboard?** Overfitting, felt rather than defined.

Closing: **an agent is a model with tools and a loop, and everything hard about them is at the joins** — how instructions are phrased, how the message format is agreed, whether anyone checks the result. Nothing they hit today was about the model being clever or stupid.

## Notes for adults

- **Spend cap before the key leaves your machine.** Non-negotiable.
- **Students edit `prompts.py` only.** If someone starts modifying `telephone.py`, that's curiosity worth encouraging — but have them copy it first so the bake-off stays fair.
- **`MAX_TOOL_TURNS = 25`** caps a confused Drawer per round. Leave it.
- **Keep the secret shapes secret.** The bake-off is the best segment and it only works once.
- **If a pair is demoralised,** have them run `--all` on Haiku to get fast cheap feedback, and set `ROUNDS = 8`. More rounds and a forgiving shape gets a win on the board.
- **If a pair finishes everything,** point them at writing a Describer that is confidently and specifically wrong. Watching the Drawer execute nonsense without a flicker of doubt is a good thing for a sixteen-year-old to see.
- No student data leaves the laptop beyond the prompts they write and the grid coordinates. There is nothing personal in this activity.
