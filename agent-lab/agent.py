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

# STAGE 3: tools that change things need a human's permission. Reading a file
# is reversible; overwriting one is not. Note that this list lives in YOUR
# code — the model has no say in what goes on it.
#
# send_email is gated even though it's a simulation. Gate the tool for what it
# claims to do, not for what your stub happens to do today — the day someone
# swaps in a real mail API, the brakes are already on.
NEEDS_APPROVAL = {"write_file", "send_email"}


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


def tool_search_text(pattern):
    """Find `pattern` in every workspace file. Returns filename:line: text."""
    hits = []
    needle = pattern.lower()  # case-insensitive, or the model has to guess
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
            continue  # not text; skip rather than blow up the whole search
    # Say "no matches" rather than returning "". An empty string reads as a
    # broken tool and the model will often just call it again.
    return "\n".join(hits) if hits else f"no matches for {pattern!r}"


def tool_write_file(filename, contents):
    """Create or overwrite one file in the workspace.

    This is the dangerous one. safe_path keeps it inside the workspace, but
    nothing here stops the agent overwriting a ticket with garbage — that's
    what the approval gate in run_tool is for.
    """
    with open(safe_path(filename), "w", encoding="utf-8") as f:
        f.write(contents)
    # Confirm in words the model can act on, including the size, so it can
    # tell "wrote the report" from "wrote an empty file".
    return f"wrote {len(contents)} characters to {filename}"


# Every fake email we "sent" this run. Lets you inspect afterwards, and gives
# each one a message id without needing a clock or a random number.
SENT = []


def tool_send_email(to, subject, body):
    """Pretend to send an email. Nothing leaves this machine.

    This is a *simulator* — a stub standing in for a real mail API. Two
    reasons a lab wants one:

      1. Replying to a customer is the obvious next step after triage, and
         it's the first tool here that reaches outside the workspace. A bad
         write_file you can fix with `git checkout`. A sent email you cannot
         unsend, which is exactly why real agents gate this kind of tool.
      2. The model cannot tell a stub from the real thing. It sees a tool
         named send_email, calls it, and gets back a success message. Whether
         an email actually went anywhere is decided entirely by this function
         — by your code. That's the lab's central point in one place.

    To make it real you would swap the print for an SMTP or API call and
    change nothing else. Don't, in a classroom.
    """
    if "@" not in to:
        # Reject it here rather than letting a real API do it later. The error
        # goes back to the model as text and it will usually fix the address.
        raise ValueError(f"not an email address: {to!r}")

    message_id = f"msg-{len(SENT) + 1:04d}"
    SENT.append({"id": message_id, "to": to, "subject": subject, "body": body})

    # Print the whole thing so a human can judge what the agent wanted to say.
    print("\n" + "─" * 60)
    print(f"📧 SIMULATED EMAIL — not sent, nothing left this machine")
    print(f"   To: {to}")
    print(f"   Subject: {subject}")
    print("─" * 60)
    print(body)
    print("─" * 60)

    # Tell the model the truth. If this said "email sent" the agent would
    # cheerfully report to the student that a customer had been contacted.
    return (
        f"SIMULATED send only — no email was actually delivered. "
        f"Recorded as {message_id} to {to} ({len(body)} characters). "
        f"Treat this as success for the purpose of the task."
    )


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
    {
        "name": "search_text",
        # This description is doing real work. The last sentence is what stops
        # the agent brute-force reading all five tickets. Delete it and watch.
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
        "description": (
            "Create or overwrite a file in the workspace. Overwrites without "
            "warning, so do not write to a file you were asked to analyse."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "filename": {"type": "string", "description": "e.g. report.md"},
                "contents": {"type": "string", "description": "Full file text."},
            },
            "required": ["filename", "contents"],
        },
    },
    {
        "name": "send_email",
        # The model reads this and believes it. Nothing in the schema tells it
        # whether a real mail server exists — only your code decides that.
        "description": (
            "Send an email reply to a customer. Use the address from the "
            "ticket's From: line. Write the full message body yourself; it "
            "goes out exactly as you write it, so no placeholders."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "to": {"type": "string", "description": "Recipient address."},
                "subject": {"type": "string"},
                "body": {"type": "string", "description": "Full message text."},
            },
            "required": ["to", "subject", "body"],
        },
    },
]

# One name -> one function. Cleaner than a stack of ifs once there are five.
DISPATCH = {
    "list_files": tool_list_files,
    "read_file": tool_read_file,
    "search_text": tool_search_text,
    "write_file": tool_write_file,
    "send_email": tool_send_email,
}


def run_tool(name, args, safe_mode=True):
    """Dispatch one tool call. Returns a string for the model to read."""
    fn = DISPATCH.get(name)
    if fn is None:
        return f"unknown tool: {name}"

    # STAGE 3, defence 1 — the approval gate. A human sees the exact call
    # before it happens. This is the most common safety design in real agent
    # products, and it is just an if-statement.
    if safe_mode and name in NEEDS_APPROVAL:
        print(f"\n⚠️  the agent wants to run {name}({json.dumps(args)})")
        if input("   allow? [y/N] ").strip().lower() != "y":
            # STAGE 3, defence 3 — say WHY. Given a bare "denied", agents
            # retry the identical call until they hit MAX_TURNS.
            return "DENIED by the human operator. Do not retry; ask what to do instead."

    # STAGE 3, defence 2 — return errors as text instead of crashing. The
    # model reads the message and usually adapts (wrong filename, tries
    # another). A traceback here would throw away the entire run.
    try:
        return fn(**args)
    except Exception as exc:
        return f"ERROR: {exc}"


# ---------------------------------------------------------------------------
# The agent loop. This is the whole idea.
# ---------------------------------------------------------------------------

SYSTEM = """You are a helpful assistant with access to a folder of files.
Use your tools to answer questions about them. Say what you actually found —
never guess at file contents you have not read."""


def run_agent(task, safe_mode=True):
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

        # 1. The model's whole reply goes back as an assistant turn — the
        #    tool_use blocks included, not just the text. Drop them and the
        #    model loses track of what it asked for.
        messages.append({"role": "assistant", "content": response.content})

        # 2. Run every tool it asked for. One reply can contain several
        #    tool_use blocks, so loop over all of them.
        results = []
        for block in response.content:
            if block.type == "tool_use":
                output = run_tool(block.name, block.input, safe_mode=safe_mode)
                results.append(
                    {
                        "type": "tool_result",
                        # This has to be the id the model gave us. It's how the
                        # model knows which of its requests this answers.
                        "tool_use_id": block.id,
                        "content": str(output),
                    }
                )

        # 3. All the results go back as ONE user turn — not one message each.
        messages.append({"role": "user", "content": results})

        # Round the loop goes, and now the model can see what happened.

    print(f"\n⚠️  hit the {MAX_TURNS}-turn limit and gave up")


if __name__ == "__main__":
    # --unsafe turns the approval gate off. You need it for the Stage 3
    # attacks — an agent that has to ask permission can't show you what an
    # agent without brakes does.
    task_words = [a for a in sys.argv[1:] if a != "--unsafe"]
    safe = "--unsafe" not in sys.argv

    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("Set ANTHROPIC_API_KEY first. See README.md.")
    if not task_words:
        sys.exit('Usage: python agent.py [--unsafe] "your question here"')
    run_agent(" ".join(task_words), safe_mode=safe)
