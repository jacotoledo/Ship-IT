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
  <img src="https://img.shields.io/badge/you%20say-ship%20it-0f766e?style=for-the-badge" alt="You say: ship it">
  <img src="https://img.shields.io/badge/answers%20in-plain%20English-d97706?style=for-the-badge" alt="Answers in plain English">
  <img src="https://img.shields.io/badge/works%20on-Linux%20%C2%B7%20Mac%20%C2%B7%20Windows-1d4ed8?style=for-the-badge" alt="Works on Linux, Mac, and Windows">
</p>

<p align="center">
  <img src="assets/mark.jpg" alt="Ship it mark: a small boat with a green check on the sail" width="96">
</p>

<p align="center">
  <kbd>🧠 Think</kbd> &nbsp;→&nbsp;
  <kbd>✂️ Keep it small</kbd> &nbsp;→&nbsp;
  <kbd>🎯 Only your task</kbd> &nbsp;→&nbsp;
  <kbd>✅ Prove it</kbd>
</p>

You do not have to learn a new workflow. You describe the change the way you already would. Three short phrases do the rest.

---

## 🗣️ Three phrases. That is the whole product.

| Say this | What you get | What it touches |
| --- | --- | --- |
| 🚢 **ship it** | It builds, fixes, or tidies the thing you named. | Only the work you asked for. |
| 🔥 **grill me** | It interviews you until the plan is clear. | No files. No code. |
| 📒 **grill with docs** | The same interview, and the decisions stay with the project. | A small project notebook, after you agree. |

You can also type `/ship-it`, `/grill-me`, or `/grill-with-docs`. Same thing.

> 💡 A typo, a rename, or a one-line fix does not need a ceremony. Say what is wrong. It fixes that line and moves on.

---

## 🚀 Try it in the next chat

Start a fresh conversation after you install the folder. Then talk like a person.

**Build something**

> ship it. Add a dark mode toggle to the settings page.

**Fix something**

> ship it. The invoice date is off by one day. Here is the failing test.

**Think before anyone writes code**

> grill me. I want people to reset a forgotten password.

**Think, and keep the words we agreed**

> grill with docs. We need one shared meaning for an order before we build checkout.

A plain **yes** accepts the suggestions in that round. When the questions stop, you get a short decision log. The agent still does not build. It waits until you accept that log and ask it to build.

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

## 🗺️ The path from idea to proof

```mermaid
flowchart TD
    A["🗣️ You describe the change"] --> B{"How big is it?"}
    B -->|"A typo or one line"| C["✂️ Fix that line"]
    B -->|"Real work"| D["🧠 State the assumptions"]
    D --> E["✂️ Write the smallest change"]
    E --> F["🎯 Edit only the task"]
    F --> G["✅ Run the project's own check"]
    C --> H["💬 A plain English answer"]
    G --> H
```

Want to argue about the plan first? Take the scenic route.

```mermaid
flowchart LR
    A["🔥 grill me"] --> B["A few clear questions"]
    B --> C["You choose"]
    C --> D["A decision log"]
    D --> E["You say: build it"]
    E --> F["🚢 ship it"]
```

During a grill, the decisions stay yours. If you do not know yet, that is a fine answer. The agent looks up facts it can read, and it does not invent words you never accepted.

---

## 📥 Make it yours in a minute

The skill is a folder. Your agent only needs to see `SKILL.md` inside it. Leave the other files next to it. They are the guides the agent opens when the job needs them.

```bash
git clone https://github.com/jacotoledo/Ship-IT.git ship-it
```

Put that `ship-it` folder where your agent already looks for skills.

<table>
  <tr>
    <td align="center" width="33%">🏠 <b>On your machine</b><br>OpenHands reads<br><code>~/.openhands/skills/ship-it</code></td>
    <td align="center" width="33%">📦 <b>In a project</b><br>If the tool loads project skills,<br>use <code>skills/ship-it</code></td>
    <td align="center" width="33%">🤝 <b>Anywhere else</b><br>Any skills folder that<br>loads a <code>SKILL.md</code></td>
  </tr>
</table>

OpenHands, as a copy-and-go example:

```bash
mkdir -p ~/.openhands/skills
rm -rf ~/.openhands/skills/ship-it
cp -a ship-it ~/.openhands/skills/ship-it
```

Open a new chat. Say `ship it` and describe the change.

🐧 🍎 🪟 The same folder works on Linux, Mac, and Windows. The skill notices the system and the console on its own. You do not configure that.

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
| `SKILL.md` | The habits and the three phrases. This is the front door. |
| `references/grill.md` | How the interview is run. |
| `references/domain.md` | How shared words get settled. |
| `references/spec-store.md` | How a bigger plan is stored in `.spec/` so the next chat remembers. |
| `references/security.md` | The careful path for secrets and trust lines. |
| `references/documents.md` | How the agent writes a README, a runbook, or release notes. |
| `scripts/` | Helpers for the project notebook. The agent runs these. You do not. |
| `SOURCES.md` | Where the ideas came from. |

The project notebook is a folder named `.spec/` in the project. The agent starts it when a plan needs shared words, a module, or a check you want tracked. A one-line fix does not grow a notebook.

</details>

---

## 🌱 Where the ideas came from

Ship it is its own skill. It is not a copy of another repository. Three MIT projects supplied the ideas, and this folder retells them in its own words.

| Idea | Thank you |
| --- | --- |
| 🧠 Think, stay small, touch only the task, prove it | [Karpathy guidelines](https://github.com/multica-ai/andrej-karpathy-skills), via observations by Andrej Karpathy |
| ✍️ Plain English | [Simple English](https://github.com/AminBlg/SimpleEnglish), in the spirit of ASD-STE100 |
| 🔥 The interview | [Matt Pocock's skills](https://github.com/mattpocock/skills): grill me, grill with docs, and domain modeling |

The official ASD-STE100 dictionary is not in this repository. It is a free download at [asd-ste100.org](https://www.asd-ste100.org/). This skill aims at that plain style. It does not claim a formal compliance certificate.

The full thank-you note is in [`SOURCES.md`](SOURCES.md).

---

## 📣 Pass it on

Ship it is ready to share. Send a friend this:

> I added a small skill to my coding agent. I say "ship it" and it thinks first, keeps the change small, and proves it works. The answers come back in plain English. https://github.com/jacotoledo/Ship-IT

<p align="center">
  <img src="assets/mark.jpg" alt="" width="72">
  <br>
  <b>Say the words. Let it ship.</b>
</p>
