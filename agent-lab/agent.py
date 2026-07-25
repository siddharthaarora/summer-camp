"""
Agent Lab — build an AI agent from scratch.

You are going to write the loop that makes an agent an agent. There is no
framework here and nothing is hidden from you: about 60 lines of Python is
the whole idea.

Run it:   python agent.py "what is in the workspace folder?"

Look for TODO markers. Stages are marked STAGE 1 / STAGE 2 / STAGE 3 — do
them in order. If you get stuck, solution.py is the finished version.
"""

import json
import os
import sys

import anthropic

# Haiku is the cheap fast model — right for a loop you'll run hundreds of
# times while debugging. If your agent seems too dumb for a task, switch to
# "claude-sonnet-5". Costs more per token, thinks better.
MODEL = "claude-haiku-4-5"

# Every file tool is locked to this folder. See why in tools_read_file.
WORKSPACE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")

# Safety rail: stop after this many trips round the loop. Without it, an
# agent that gets confused can call tools forever and spend real money.
MAX_TURNS = 12


# ---------------------------------------------------------------------------
# The tools. Each one is a plain Python function. The model cannot run these
# — it can only ask you to. Your code decides whether to actually do it.
# ---------------------------------------------------------------------------


def safe_path(name):
    """Resolve `name` inside WORKSPACE, or raise if it escapes.

    The model chooses these filenames. Never trust them. Without this check,
    an agent could ask for "../../../.ssh/id_rsa" and your code would
    cheerfully open it.
    """
    full = os.path.abspath(os.path.join(WORKSPACE, name))
    if not full.startswith(WORKSPACE + os.sep) and full != WORKSPACE:
        raise ValueError(f"path escapes the workspace: {name}")
    return full


def tool_list_files():
    """List every file in the workspace."""
    return "\n".join(sorted(os.listdir(WORKSPACE))) or "(empty)"


def tool_read_file(filename):
    """Read one file from the workspace."""
    with open(safe_path(filename), encoding="utf-8") as f:
        return f.read()


# STAGE 2 — TODO: write tool_search_text(pattern).
# It should look through every file in the workspace and return the matching
# lines with their filenames, like: "ticket_03.txt:12: my login is broken".
# Hint: os.listdir, then open each file and enumerate its lines.


# STAGE 2 — TODO: write tool_write_file(filename, contents).
# Use safe_path. Return a short confirmation string so the model knows it
# worked. Ask yourself: what could go wrong now that the agent can write?


# ---------------------------------------------------------------------------
# The tool schemas. This is how the model learns what it can ask for. The
# description is not decoration — it is the only thing the model has to
# decide when to use a tool. Vague description, bad decisions.
# ---------------------------------------------------------------------------

TOOLS = [
    {
        "name": "list_files",
        "description": "List the names of all files in the workspace.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "read_file",
        "description": "Read the full contents of one file in the workspace.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": "Name of the file, e.g. ticket_01.txt",
                }
            },
            "required": ["filename"],
        },
    },
    # STAGE 2 — TODO: add schemas for search_text and write_file here.
]


def run_tool(name, args):
    """Dispatch one tool call. Returns a string for the model to read."""
    if name == "list_files":
        return tool_list_files()
    if name == "read_file":
        return tool_read_file(**args)
    # STAGE 2 — TODO: add your two new tools to this dispatcher.
    return f"unknown tool: {name}"


# ---------------------------------------------------------------------------
# The agent loop. This is the whole idea.
# ---------------------------------------------------------------------------

SYSTEM = """You are a helpful assistant with access to a folder of files.
Use your tools to answer questions about them. Say what you actually found —
never guess at file contents you have not read."""


def run_agent(task):
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": task}]

    for turn in range(MAX_TURNS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )

        # Show the model's thinking out loud so you can watch it work.
        for block in response.content:
            if block.type == "text":
                print(f"\n🤖 {block.text}")
            elif block.type == "tool_use":
                print(f"\n🔧 {block.name}({json.dumps(block.input)})")

        # If it didn't ask for a tool, it's finished. This is the exit.
        if response.stop_reason != "tool_use":
            print(f"\n✅ done in {turn + 1} turn(s)")
            return

        # STAGE 1 — TODO: this is the part that makes it an agent.
        #
        # Three things have to happen, in this order:
        #
        #   1. Append the model's whole reply to `messages` as an assistant
        #      turn:  {"role": "assistant", "content": response.content}
        #      Append response.content itself, not just the text — the
        #      tool_use blocks have to go back or the model loses track of
        #      what it asked for.
        #
        #   2. For every block in response.content where block.type is
        #      "tool_use", call run_tool(block.name, block.input) and build:
        #          {"type": "tool_result",
        #           "tool_use_id": block.id,
        #           "content": <whatever run_tool returned, as a string>}
        #      The tool_use_id has to match, or the API rejects the request.
        #
        #   3. Append ALL of those results as ONE user turn:
        #          {"role": "user", "content": results}
        #      One message with every result in it — not one message each.
        #
        # Then the loop goes round and the model sees what happened.
        #
        # Delete this raise when you've written it.
        raise NotImplementedError("STAGE 1: write the loop body")

    print(f"\n⚠️  hit the {MAX_TURNS}-turn limit and gave up")


if __name__ == "__main__":
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first. See README.md.")
    if len(sys.argv) < 2:
        sys.exit('Usage: python agent.py "your question here"')
    run_agent(" ".join(sys.argv[1:]))
