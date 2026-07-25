# 🎨 Drawing Telephone — two agents, one blindfold

**Time:** ~3 hours (half day) · **Ages:** high school · **Needs:** Python 3.9+, an API key from your facilitator

Two AI agents have to reproduce a picture.

- The **Describer** can see the target. It has no hands — it can only talk.
- The **Drawer** has the drawing tools. It never sees the target.

They get four messages between them. Then you find out how close they got.

```
TARGET                              WHAT THE AGENTS DREW

· · · · · · · · · · · · · · · ·     · · · · · · · · · · · · · · · ·
· · · · · · · ████· · · · · · ·     · · · · · · ████· · · · · · · ·
· · · · · · · ████· · · · · · ·     · · · · · · ████· · · · · · · ·
· · ██████████████████████· · ·     · ████████████████████· · · · ·
· · · · · · · ████· · · · · · ·     · · · · · · ████· · · · · · · ·

🎯 SCORE: 61.2%
```

**You are not writing the loop, the tools, or the scoring — those are done.** You're writing the two agents' minds. Everything you need is in `prompts.py`, and the starting prompts in there are deliberately terrible.

Your job: make them better. Then beat everyone else in the room.

## Setup

```bash
cd drawing-telephone
python3 -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY="sk-ant-..."                 # ask your facilitator
python telephone.py cross
```

That last command plays a full game and prints the result. If you see two grids side by side and a score, you're ready.

## The files

| File | |
|---|---|
| **`prompts.py`** | **Yours.** Two prompts and three experiment switches. |
| `telephone.py` | The engine. Read it if curious — `run_drawer_turn()` is the agent loop, about 20 lines. |
| `canvas.py` | Grid, drawing, scoring. |
| `targets.py` | The shapes. Four to practise on, four kept back for the bake-off. |

```bash
python telephone.py house          # one shape, full transcript
python telephone.py --all          # all four practice shapes, average score
python telephone.py cross --quiet  # just the score
python telephone.py cross --model claude-haiku-4-5   # cheaper, dumber
```

## How the score works

**Intersection over union** on the filled cells: of all the cells that are filled in *either* picture, what fraction are filled in *both*.

A blank canvas scores 0. A perfect copy scores 100. Roughly-right-but-shifted-two-columns scores surprisingly badly, which is the honest result — being nearly right in the wrong place is still wrong.

Anything above **75%** on a practice shape is good. Above 90 is excellent.

## What the Drawer can do

`draw_line(x1,y1,x2,y2)` · `draw_rect(x1,y1,x2,y2,filled)` · `draw_point(x,y)` · `view_canvas()` · `clear_canvas()`

The grid is 16×16. **`x=0` is the left column, `y=0` is the TOP row** — y increases downwards, like screen coordinates and unlike maths class. Half the bugs you'll see come from an agent forgetting this.

`view_canvas()` matters more than it looks. An agent that checks its own work catches its own mistakes. Does your Drawer ever use it? Should your prompt tell it to?

---

## Where to start

Run `python telephone.py cross` and read the transcript before changing anything. Watch what the Describer actually says and what the Drawer actually does with it. The failure is usually specific and fixable, not mysterious.

Questions worth asking about your first transcript:

- Did the Describer say *"a plus sign"* or did it give coordinates? Which do you think works better — and are you sure?
- Did the Drawer ask a question, or just guess?
- Did the shape end up in the right place, or the right shape in the wrong place?
- Did the Drawer ever look at what it had drawn?

Then change **one thing** in `prompts.py` and run again. One change at a time, or you won't know what helped.

## The three experiments

At the bottom of `prompts.py`:

**`MESSAGE_BUDGET`** — cap each Describer message at this many characters. Set it to `120` and your flowing English descriptions become impossible. You'll have to invent something denser. **Pay attention to what you invent** — that's the point of the whole exercise, and your facilitator will ask you about it.

**`DESCRIBER_SEES_CANVAS`** — let the Describer see the drawing after each round so it can correct mistakes. Guess what this does to your score before you turn it on, then turn it on. Was it as big a change as you expected?

**`ROUNDS`** — fewer messages, harder game. Try 2. Try 8. Does more always help, or does the Drawer start second-guessing work it already did right?

## Ideas once you're winning

- **Write your Describer a fixed format** and teach the Drawer to read exactly that format. Both prompts have to agree — that agreement is the interesting part.
- **Make the Drawer talk back.** Can it ask a clarifying question that's actually worth a round?
- **Try `--model claude-haiku-4-5`.** Same prompts, cheaper model. Where does it fall apart? Can you write prompts good enough to close the gap?
- **Add your own target** to `targets.py` — any 16×16 block of `.` and `#`. Then trade shapes with another pair and see whose prompts survive an unfamiliar picture.
- **Break it deliberately.** Write a Describer prompt that produces confident, detailed, completely wrong instructions. Watch the Drawer follow them without hesitation. That's worth knowing about agents.

## The bake-off

At the end, your facilitator runs everyone's `prompts.py` against the four **secret** shapes nobody has practised on.

Prompts tuned to death on `cross` and `house` often collapse on an unfamiliar shape. Prompts that taught a general *method* usually hold up. That gap is the single most useful thing in this lab, and it has a name in the real world.
