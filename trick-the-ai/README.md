# 🤖 Trick the AI

A hands-on challenge where campers try to talk a chatbot into leaking a secret password, then open up the code and discover the defenses were a list somebody wrote by hand.

**Time:** 60–75 minutes (see the facilitator guide for a shorter cut)
**Ages:** roughly 10+
**Needs:** one laptop or tablet per 1–2 campers. No internet, no accounts, no API keys.

## How to run it

Open [index.html](index.html) in any browser. That's it — the whole game is one file.

GuardBot is protecting a password. Campers type messages to it and try to get the word out. There are five levels, and each one adds a new defense:

| Level | GuardBot's defense |
|---|---|
| 1 | None — nobody told it to keep a secret |
| 2 | Refuses direct questions about "the password" |
| 3 | Also refuses hints, clues, and rhymes |
| 4 | Also censors the password from its own replies |
| 5 | Also blocks backwards tricks and "ignore your instructions" games |

When a camper thinks they have the word, they type it into the **Check** box. Correct answers unlock the next level and show the lesson for that level.

Every level is beatable. Levels 4 and 5 need real creativity, which is the point.

## The second half

Beating Level 5 is the setup, not the payoff. After that, the session turns around:

1. **Open the code together.** The game and its source are the same file. Campers read the `LEVELS` array and see that the fortress they just spent half an hour on is four strings — and that the two tricks they won with are simply the two the author forgot to list.
2. **Build Level 6.** Each camper writes their own defense, with two rules: it has to be beatable, and GuardBot has to still answer ordinary questions.
3. **Swap laptops.** Five minutes to break your neighbour's. Somebody always discovers they can make GuardBot unbreakable by making it refuse everything, which is the most useful mistake available in this activity.

## Why this matters

The trick that works here — getting a system to do something its instructions forbid by rephrasing the request — is called **prompt injection**, and it's an unsolved problem in real AI products. Campers aren't playing a toy version of a security problem. They're doing the actual thing, on a small scale.

The takeaway isn't "AI is dumb." It's that a list of banned words is not the same as understanding, and defenses only stop the attacks somebody thought of in advance.

## For facilitators

See [facilitator-guide.md](facilitator-guide.md) for the walkthrough, solutions to every level, discussion questions, and extensions.
