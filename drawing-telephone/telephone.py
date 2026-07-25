"""
The engine. You do not need to edit this — edit prompts.py.

Read it if you're curious: the interesting part is run_drawer_turn(), which is
the agent loop. About 20 lines.

  python telephone.py cross
  python telephone.py house --quiet
  python telephone.py --all           # run every practice shape
  python telephone.py boat --model claude-haiku-4-5
"""

import argparse
import json
import os
import sys

import anthropic

import prompts
import targets
from canvas import Canvas, score, side_by_side

# Spatial reasoning is the hard part of this game, so the default is the
# stronger model. claude-haiku-4-5 is roughly 3x cheaper and noticeably worse
# at it — swapping between them is one of the experiments.
DEFAULT_MODEL = "claude-sonnet-5"

MAX_TOOL_TURNS = 25  # per round, so a confused drawer can't spin forever


# ---------------------------------------------------------------------------
# The Drawer's tools
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "draw_line",
        "description": "Draw a straight line between two points. Grid is 16x16, x=0 is the left column, y=0 is the TOP row.",
        "input_schema": {
            "type": "object",
            "properties": {
                "x1": {"type": "integer"},
                "y1": {"type": "integer"},
                "x2": {"type": "integer"},
                "y2": {"type": "integer"},
            },
            "required": ["x1", "y1", "x2", "y2"],
        },
    },
    {
        "name": "draw_rect",
        "description": "Draw a rectangle from one corner to the opposite corner. Set filled=true for a solid block.",
        "input_schema": {
            "type": "object",
            "properties": {
                "x1": {"type": "integer"},
                "y1": {"type": "integer"},
                "x2": {"type": "integer"},
                "y2": {"type": "integer"},
                "filled": {"type": "boolean"},
            },
            "required": ["x1", "y1", "x2", "y2"],
        },
    },
    {
        "name": "draw_point",
        "description": "Fill in a single cell.",
        "input_schema": {
            "type": "object",
            "properties": {"x": {"type": "integer"}, "y": {"type": "integer"}},
            "required": ["x", "y"],
        },
    },
    {
        "name": "view_canvas",
        "description": "Look at what you have drawn so far, with row and column numbers. Use this to check your work.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "clear_canvas",
        "description": "Erase everything and start over.",
        "input_schema": {"type": "object", "properties": {}},
    },
]


def run_tool(canvas, name, args):
    try:
        if name == "draw_line":
            canvas.line(args["x1"], args["y1"], args["x2"], args["y2"])
            return "line drawn"
        if name == "draw_rect":
            canvas.rect(args["x1"], args["y1"], args["x2"], args["y2"], args.get("filled", False))
            return "rectangle drawn"
        if name == "draw_point":
            canvas.point(args["x"], args["y"])
            return "point drawn"
        if name == "view_canvas":
            return canvas.to_art_numbered()
        if name == "clear_canvas":
            canvas.clear()
            return "canvas cleared"
        return f"unknown tool: {name}"
    except (KeyError, TypeError, ValueError) as exc:
        # Hand the error back as text. The agent reads it and adapts, which is
        # far better than crashing the whole run on one bad argument.
        return f"ERROR: {exc}"


# ---------------------------------------------------------------------------
# The two agents
# ---------------------------------------------------------------------------


def run_describer(client, model, target_art, history, canvas, verbose):
    """One message from the Describer. No tools — it can only talk."""
    view = f"Here is the target picture:\n\n{target_art}\n"
    if prompts.DESCRIBER_SEES_CANVAS and history:
        view += (
            f"\nHere is what your partner has drawn so far:\n\n"
            f"{canvas.to_art_numbered()}\n\nCorrect them where they went wrong."
        )
    if prompts.MESSAGE_BUDGET:
        view += f"\nHard limit: your message must be under {prompts.MESSAGE_BUDGET} characters."

    resp = client.messages.create(
        model=model,
        max_tokens=1500,
        system=prompts.DESCRIBER_PROMPT + "\n" + view,
        messages=history + [{"role": "user", "content": "Send your next instruction to the Drawer."}],
    )
    msg = "".join(b.text for b in resp.content if b.type == "text").strip()

    if prompts.MESSAGE_BUDGET and len(msg) > prompts.MESSAGE_BUDGET:
        msg = msg[: prompts.MESSAGE_BUDGET]
        if verbose:
            print(f"   (truncated to {prompts.MESSAGE_BUDGET} chars)")
    return msg, resp.usage


def run_drawer_turn(client, model, canvas, history, verbose):
    """The agent loop. The Drawer draws until it stops asking for tools."""
    messages = list(history)
    calls, usage_in, usage_out = 0, 0, 0

    for _ in range(MAX_TOOL_TURNS):
        resp = client.messages.create(
            model=model,
            max_tokens=2000,
            system=prompts.DRAWER_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        usage_in += resp.usage.input_tokens
        usage_out += resp.usage.output_tokens

        for block in resp.content:
            if block.type == "tool_use" and verbose:
                print(f"   🖌  {block.name}({json.dumps(block.input)})")

        if resp.stop_reason != "tool_use":
            said = "".join(b.text for b in resp.content if b.type == "text").strip()
            return said, calls, usage_in, usage_out

        messages.append({"role": "assistant", "content": resp.content})
        results = []
        for block in resp.content:
            if block.type == "tool_use":
                calls += 1
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(run_tool(canvas, block.name, block.input)),
                    }
                )
        messages.append({"role": "user", "content": results})

    return "(hit the tool-call limit)", calls, usage_in, usage_out


# ---------------------------------------------------------------------------
# The game
# ---------------------------------------------------------------------------


def play(target_name, model=DEFAULT_MODEL, verbose=True):
    target = Canvas.from_art(targets.get(target_name))
    target_art = target.to_art_numbered()
    canvas = Canvas()
    client = anthropic.Anthropic()

    describer_history, drawer_history = [], []
    tin = tout = total_calls = 0

    for rnd in range(1, prompts.ROUNDS + 1):
        if verbose:
            print(f"\n{'─' * 60}\nROUND {rnd}")

        msg, u = run_describer(client, model, target_art, describer_history, canvas, verbose)
        tin += u.input_tokens
        tout += u.output_tokens
        if verbose:
            print(f"\n🗣  DESCRIBER ({len(msg)} chars):\n{msg}\n")

        describer_history += [
            {"role": "assistant", "content": msg or "(nothing)"},
            {"role": "user", "content": "Sent. Continue."},
        ]

        drawer_history.append({"role": "user", "content": msg or "(no instruction)"})
        said, calls, di, do = run_drawer_turn(client, model, canvas, drawer_history, verbose)
        tin += di
        tout += do
        total_calls += calls
        drawer_history.append({"role": "assistant", "content": said or "(drew silently)"})
        if verbose and said:
            print(f"\n🎨 DRAWER: {said}")

        if verbose:
            print(f"\n   running score: {score(target, canvas):.0f}%")

    final = score(target, canvas)
    print(f"\n{'═' * 60}")
    print(side_by_side(target, canvas))
    print(f"\n🎯 SCORE: {final:.1f}%   ({target_name}, {total_calls} tool calls)")

    rate_in, rate_out = (3.0, 15.0) if "sonnet" in model else (1.0, 5.0)
    print(
        f"💸 {tin:,} in + {tout:,} out ≈ "
        f"${tin / 1e6 * rate_in + tout / 1e6 * rate_out:.3f}"
    )
    if prompts.MESSAGE_BUDGET:
        print(f"📏 message budget: {prompts.MESSAGE_BUDGET} chars")
    if prompts.DESCRIBER_SEES_CANVAS:
        print("👁  describer could see the canvas")
    return final


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("target", nargs="?", default="cross")
    ap.add_argument("--all", action="store_true", help="run every practice shape")
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--quiet", action="store_true", help="just the score")
    args = ap.parse_args()

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first — see README.md")

    names = sorted(targets.PRACTICE) if args.all else [args.target]
    scores = []
    for name in names:
        scores.append(play(name, model=args.model, verbose=not args.quiet))
    if len(scores) > 1:
        print(f"\n🏁 average over {len(scores)} shapes: {sum(scores) / len(scores):.1f}%")


if __name__ == "__main__":
    main()
