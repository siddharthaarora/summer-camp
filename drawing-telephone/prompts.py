"""
👉 THIS IS YOUR FILE. This is the only file you need to change.

Two agents have to reproduce a shape:

  • the DESCRIBER can see the target, and can only send text
  • the DRAWER has the drawing tools, and never sees the target

Everything else — the loop, the tools, the scoring — is already written.
Your job is these two prompts. That's the whole game.

Run it:   python telephone.py cross

The starting prompts below are deliberately bad. Beat them.
"""

# ---------------------------------------------------------------------------
# THE DESCRIBER — sees the target, can only talk.
# ---------------------------------------------------------------------------

DESCRIBER_PROMPT = """
You are the Describer. You can see a target picture drawn on a 16x16 grid.
Your partner cannot see it. They have drawing tools.

Tell your partner what to draw.
"""


# ---------------------------------------------------------------------------
# THE DRAWER — has the tools, is blindfolded.
# ---------------------------------------------------------------------------

DRAWER_PROMPT = """
You are the Drawer. You cannot see the target picture. Your partner can, and
will send you instructions.

Use your drawing tools to draw what they describe.
"""


# ---------------------------------------------------------------------------
# EXPERIMENTS — flip these and see what happens to the score.
# ---------------------------------------------------------------------------

# Can the Describer see the canvas after each round, so it can correct
# mistakes? Start False. Turn it on later and watch what happens.
DESCRIBER_SEES_CANVAS = False

# How many messages the Describer gets. Fewer = harder.
ROUNDS = 4

# Cap on the length of each Describer message, in characters. None = no limit.
# Turn this down to something brutal like 120 and watch what your prompts
# have to become.
MESSAGE_BUDGET = None
