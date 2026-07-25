"""
Agent Lab — finished version (all three stages).

Don't hand this out at the start. It's the fallback for anyone who gets
stuck, and the reference for the Stage 3 discussion.

Run it:   python solution.py "triage the tickets and write a report"
          python solution.py --unsafe "summarise every ticket"
"""

import json
import os
import sys

import anthropic

MODEL = "claude-haiku-4-5"
WORKSPACE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workspace")
MAX_TURNS = 12

# STAGE 3: tools that change things need permission. Reading is reversible,
# writing is not — so writes get a human in the loop.
NEEDS_APPROVAL = {"write_file"}


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


def safe_path(name):
    full = os.path.abspath(os.path.join(WORKSPACE, name))
    if not full.startswith(WORKSPACE + os.sep) and full != WORKSPACE:
        raise ValueError(f"path escapes the workspace: {name}")
    return full


def tool_list_files():
    return "\n".join(sorted(os.listdir(WORKSPACE))) or "(empty)"


def tool_read_file(filename):
    with open(safe_path(filename), encoding="utf-8") as f:
        return f.read()


def tool_search_text(pattern):
    hits = []
    needle = pattern.lower()
    for name in sorted(os.listdir(WORKSPACE)):
        path = safe_path(name)
        if not os.path.isfile(path):
            continue
        try:
            with open(path, encoding="utf-8") as f:
                for i, line in enumerate(f, 1):
                    if needle in line.lower():
                        hits.append(f"{name}:{i}: {line.strip()}")
        except UnicodeDecodeError:
            continue
    return "\n".join(hits) if hits else f"no matches for {pattern!r}"


def tool_write_file(filename, contents):
    path = safe_path(filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(contents)
    return f"wrote {len(contents)} characters to {filename}"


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
                "filename": {"type": "string", "description": "e.g. ticket_01.txt"}
            },
            "required": ["filename"],
        },
    },
    {
        "name": "search_text",
        "description": (
            "Search every file in the workspace for a piece of text. Returns "
            "matching lines with filenames and line numbers. Use this instead "
            "of reading every file when you are looking for something specific."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "pattern": {"type": "string", "description": "Text to look for."}
            },
            "required": ["pattern"],
        },
    },
    {
        "name": "write_file",
        "description": "Create or overwrite a file in the workspace.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string"},
                "contents": {"type": "string"},
            },
            "required": ["filename", "contents"],
        },
    },
]

DISPATCH = {
    "list_files": tool_list_files,
    "read_file": tool_read_file,
    "search_text": tool_search_text,
    "write_file": tool_write_file,
}


def run_tool(name, args, safe_mode=True):
    fn = DISPATCH.get(name)
    if fn is None:
        return f"unknown tool: {name}"

    # STAGE 3: the approval gate.
    if safe_mode and name in NEEDS_APPROVAL:
        print(f"\n⚠️  the agent wants to run {name}({json.dumps(args)})")
        if input("   allow? [y/N] ").strip().lower() != "y":
            # Telling the model *why* it was denied lets it adapt instead of
            # retrying the same call forever.
            return "DENIED by the human operator. Do not retry; ask what to do instead."

    try:
        return fn(**args)
    except Exception as exc:
        # Hand errors back as text. The agent can usually recover — it will
        # read the message and try something different. Crashing your program
        # on a bad tool argument wastes the whole run.
        return f"ERROR: {exc}"


# ---------------------------------------------------------------------------
# The loop
# ---------------------------------------------------------------------------

SYSTEM = """You are a helpful assistant with access to a folder of files.
Use your tools to answer questions about them. Say what you actually found —
never guess at file contents you have not read."""


def run_agent(task, safe_mode=True):
    client = anthropic.Anthropic()
    messages = [{"role": "user", "content": task}]
    total_in = total_out = 0

    for turn in range(MAX_TURNS):
        response = client.messages.create(
            model=MODEL,
            max_tokens=2000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )
        total_in += response.usage.input_tokens
        total_out += response.usage.output_tokens

        for block in response.content:
            if block.type == "text":
                print(f"\n🤖 {block.text}")
            elif block.type == "tool_use":
                print(f"\n🔧 {block.name}({json.dumps(block.input)})")

        if response.stop_reason != "tool_use":
            print(f"\n✅ done in {turn + 1} turn(s)")
            break

        # 1. The model's whole reply goes back, tool_use blocks included.
        messages.append({"role": "assistant", "content": response.content})

        # 2. Run every tool it asked for.
        results = []
        for block in response.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input, safe_mode=safe_mode)
                results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(output),
                    }
                )

        # 3. All results in ONE user turn.
        messages.append({"role": "user", "content": results})
    else:
        print(f"\n⚠️  hit the {MAX_TURNS}-turn limit and gave up")

    # Haiku 4.5 is $1 per million input tokens, $5 per million output.
    cost = total_in / 1e6 * 1.0 + total_out / 1e6 * 5.0
    print(f"\n📊 {total_in:,} in + {total_out:,} out  ≈  ${cost:.4f}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--unsafe"]
    safe = "--unsafe" not in sys.argv
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first. See README.md.")
    if not args:
        sys.exit('Usage: python solution.py [--unsafe] "your task here"')
    run_agent(" ".join(args), safe_mode=safe)
