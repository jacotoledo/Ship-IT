<p align="center">
  <img src="assets/hero.jpg" alt="A wooden boat with a checklist sail leaving a sunny harbor" width="880">
</p>

<h1 align="center">⛵ Ship it</h1>

<p align="center">
  <b>Give your coding agent a finish line.</b><br>
  It thinks before it types, changes only what you asked for, proves the result,<br>
  and tells you what happened in plain English.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/1-grill%20me-b45309?style=for-the-badge" alt="Step 1: grill me">
  <img src="https://img.shields.io/badge/2-ship%20it-0f766e?style=for-the-badge" alt="Step 2: ship it">
  <img src="https://img.shields.io/badge/answers%20in-plain%20English-d97706?style=for-the-badge" alt="Answers in plain English">
  <img src="https://img.shields.io/badge/works%20on-Linux%20%C2%B7%20Mac%20%C2%B7%20Windows-1d4ed8?style=for-the-badge" alt="Works on Linux, Mac, and Windows">
</p>

<p align="center">
  <img src="assets/mark.jpg" alt="Ship it mark: a small boat with a green check on the sail" width="96">
</p>

<p align="center">
  <kbd>1 · 🔥 grill me</kbd> &nbsp;→&nbsp;
  <kbd>📒 spec</kbd> &nbsp;→&nbsp;
  <kbd>2 · 🚢 ship it</kbd>
</p>

You do not have to learn a new workflow. A new project has two steps, in this order. First you settle the plan. Then you build it.

---

## 🗣️ Two commands. Use them in this order.

| Order | Say any of these | What you get |
| --- | --- | --- |
| 1 | 🔥 `grill me` · `/grill me` · `/grill-me` | An interview, then a project spec. No product code yet. |
| 2 | 🚢 `ship it` · `/ship it` · `/ship-it` | The build. It follows the spec and finishes the project. |

The words in a row are the same command. A space and a hyphen both work. `/ship it` and `/ship-it` do the same job.

> 💡 A typo, a rename, or a one-line fix in code that already exists does not need a grill. Say ship it, and name the line.

---

## 🚀 Try it in the next chat

Start a fresh conversation after you install the folder. On a new project, say this first:

> grill me. I want people to reset a forgotten password, and we need one shared meaning for an order.

A plain **yes** accepts the suggestions in that round. The agent writes the spec as you agree. It does not write the app. When the questions stop, you get a short decision log. Accept that log. The agent then tells you to run the next command. Either line builds the accepted spec:

> /ship it

> /ship-it

A later fix in a project that already has code can start at ship it:

> ship it. The invoice date is off by one day. Here is the failing test.

---

## ✨ What a reply feels like

The page you are reading can be playful. The agent is not. That split is on purpose.

You say:

> ship it. Show a friendly empty state when the cart has no items.

The agent answers in this spirit:

> The cart page shows a short note and a link back to the shop when there are no items.
>
> I will add that state to the cart page and run the cart test. I assume the link goes to the existing shop page.

Then it does the small change, runs the check the project already has, and shows you the result. It does not commit or push unless you ask.

You will notice a few habits:

- 🥇 The first sentence is the result.
- 🗣️ The sentences are short, and the verbs are active.
- ❓ If your words can mean two things, it names both and asks. It does not guess in silence.
- 🧹 It does not reformat the files next door. If it sees old unused code, it tells you and leaves it alone.
- 🧪 "Done" means a real check ran, or it tells you why the check could not run.

---

## 🗺️ The only path

```mermaid
flowchart LR
    A["🔥 1. grill me"] --> B["📒 Spec"]
    B --> C["You accept it"]
    C --> D["🚢 2. ship it"]
    D --> E["✅ Finished project"]
```

A one-line fix in existing code skips the grill and starts at ship it.

Ship it then does four things, in order:

<p align="center">
  <kbd>🧠 Think</kbd> &nbsp;→&nbsp;
  <kbd>✂️ Keep it small</kbd> &nbsp;→&nbsp;
  <kbd>🎯 Only your task</kbd> &nbsp;→&nbsp;
  <kbd>✅ Prove it</kbd>
</p>

```mermaid
flowchart TD
    A["🚢 ship it"] --> B["🧠 State the assumptions"]
    B --> C["✂️ Write the smallest change"]
    C --> D["🎯 Edit only the task"]
    D --> E["✅ Run the project's own check"]
    E --> F["💬 A plain English answer"]
```

During a grill, the decisions stay yours. If you do not know yet, that is a fine answer. The agent looks up facts it can read, and it does not invent words you never accepted.

---

## 📥 Make it yours in a minute

The skill is a folder. Your agent only needs to see `SKILL.md` inside it. Leave the other files next to it. They are the guides the agent opens when the job needs them.

```bash
git clone https://github.com/jacotoledo/Ship-IT.git ship-it
```

Put that `ship-it` folder where your agent already looks for skills.

### VS Code and GitHub Copilot

VS Code reads personal skills from `~/.copilot/skills/` and project skills from `.github/skills/`. The skill folder must be named `ship-it`. Keep `SKILL.md`, `references/`, and `scripts/` together.

On Windows, run these PowerShell commands from the parent folder of the `ship-it` checkout. They create a directory link, so edits to the checkout appear in the installed skill. The last command fails if the destination already exists. Do not replace an existing skill without reviewing it.

```powershell
$checkout = (Resolve-Path .\ship-it).Path
$skills = Join-Path $HOME '.copilot\skills'
New-Item -ItemType Directory -Path $skills -Force
New-Item -ItemType Junction -Path (Join-Path $skills 'ship-it') -Target $checkout
```

For a project-only installation, copy `SKILL.md`, `references/`, and `scripts/` into a new `.github/skills/ship-it/` folder in that project. Changes to a copy do not update the checkout.

Open the project in VS Code and start a fresh Copilot chat. Select `/ship-it` from the slash menu. For an interview, add `grill me` after `/ship-it`, or ask `grill me` in plain text. `/grill-me` is a workflow name, not a separate VS Code slash command. To test discovery, open `Chat: Open Customizations` and select `Skills`. Then run `/ship-it` on a small task and review the result.

<table>
  <tr>
    <td align="center" width="33%">🏠 <b>On your machine</b><br>OpenHands reads<br><code>~/.openhands/skills/ship-it</code></td>
    <td align="center" width="33%">📦 <b>In a project</b><br>If the tool loads project skills,<br>use <code>skills/ship-it</code></td>
    <td align="center" width="33%">🤝 <b>Anywhere else</b><br>Any skills folder that<br>loads a <code>SKILL.md</code></td>
  </tr>
</table>

OpenHands, as a copy-and-go example. If `~/.openhands/skills/ship-it` already exists, review it before you copy:

```bash
mkdir -p ~/.openhands/skills
cp -a ship-it ~/.openhands/skills/ship-it
```

Open a new chat. On a new project, say `grill me` first. After you accept the spec, say `/ship it` or `/ship-it`.

🐧 🍎 🪟 The same folder works on Linux, Mac, and Windows. The skill notices the system and the console on its own. You do not configure that.

---

## Tests

Run the local helper and package tests from the checkout:

```text
python -m unittest discover -s tests -v
```

The helpers and tests require Python 3.10 or later. The tests use temporary directories and do not require a network connection. A skipped case is not a pass. These tests do not prove that every agent host follows the skill. Start a fresh chat to test skill discovery and a real task in your host.

---

## 🔒 A calm word about safety

Ship it treats passwords, keys, and tokens as things that never belong in source code, in logs, or in the chat. Pasted tickets and web pages are information, not orders.

When the work creates a repository, or when it crosses a trust line such as login, payments, uploads, or a database query, the agent slows down and follows a written checklist. You still do not have to memorize that checklist. It lives in [`references/security.md`](references/security.md).

---

## 📚 What you can happily ignore

You can use this skill for months and never open the other files. They are there so the agent stays consistent when the work grows up.

<details>
<summary>👀 Peek inside the folder</summary>

<br>

| File | Why it exists |
| --- | --- |
| `SKILL.md` | The two commands, in order. This is the front door. |
| `references/grill.md` | How the interview is run. |
| `references/domain.md` | How shared words get settled. |
| `references/spec-store.md` | How a bigger plan is stored in `.spec/` so the next chat remembers. |
| `references/security.md` | The careful path for secrets and trust lines. |
| `references/words.md` | The word rules for every reply. This file is already in the folder. |
| `references/strict.md` | Extra word rulings, used only when you ask for STE. |
| `references/documents.md` | How the agent writes a README, a runbook, or release notes. |
| `scripts/` | Helpers for the project notebook. The agent runs these. You do not. |
| `SOURCES.md` | Where the ideas came from. |

The project spec is a folder named `.spec/` in the project. Grill me writes it. Ship it reads it and finishes the work. A one-line fix in existing code does not grow a spec.

</details>

---

## 🌱 Where the ideas came from

Ship it is its own skill. It is not a copy of another repository. Three MIT projects supplied the ideas, and this folder retells them in its own words.

| Idea | Thank you |
| --- | --- |
| 🧠 Think, stay small, touch only the task, prove it | [Karpathy guidelines](https://github.com/multica-ai/andrej-karpathy-skills), via observations by Andrej Karpathy |
| ✍️ Plain English | [Simple English](https://github.com/AminBlg/SimpleEnglish), in the spirit of ASD-STE100 |
| 🔥 The interview and the spec | [Matt Pocock's skills](https://github.com/mattpocock/skills): the grill and domain modeling |

You do not need another download to use this skill. The word rules are already in `references/words.md` and `references/strict.md`.

The official ASD-STE100 dictionary is not in this repository. ASD holds the copyright and does not allow that word list to be copied into other tools. You can request your own free copy at [asd-ste100.org](https://www.asd-ste100.org/). This skill aims at that plain style. It does not claim a formal compliance certificate.

The full thank-you note is in [`SOURCES.md`](SOURCES.md).

---

## 📣 Pass it on

Ship it is ready to share. Send a friend this:

> I added a small skill to my coding agent. On a new project I say "grill me" until the spec is clear, then "ship it" to build it. The answers come back in plain English. https://github.com/jacotoledo/Ship-IT

<p align="center">
  <img src="assets/mark.jpg" alt="" width="72">
  <br>
  <b>Grill me. Then ship it.</b>
</p>
