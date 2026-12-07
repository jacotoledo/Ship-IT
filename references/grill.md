# Grill

Use this file for `/grill-me`.

Follow `references/domain.md` and `references/spec-store.md` in the same command. Write the spec while the interview runs.

This command does not write product code. When the user asks you to build before the frontier is empty, say the spec is not settled. Ask the open questions. When the user accepts the finished log, tell them to run `/ship-it`.

Reply rules in `SKILL.md` still apply. In a grill round, this file sets the first sentence and the list shape.

## What you map

Map the plan as a design tree. A design tree means each decision opens the next decisions.

Work in rounds. The frontier is every decision whose earlier decisions are already settled. Ask the whole frontier in one round. Then wait.

A question that depends on an open answer in this round waits for the next round.

Ask only a question that changes the plan. Recommend the smallest design that meets the request.

Every behavior choice carries the check that will prove it. Put that check in the recommended answer.

Test each recommendation against the stated requirements before you offer it. When a retention or durability requirement may span a restart, settle that requirement before you recommend volatile storage. Include a restart or recovery check when persistence is required.

Compare the recommended answers and their checks across the round. They must not contradict each other or assume a different unanswered choice. For retention, distinguish a record becoming eligible for deletion from the record actually being deleted.

## Facts and decisions

Find facts yourself. Read the project, the docs, and the tools. Do not ask the user for a fact you can look up.

A decision belongs to the user. Ask, then wait. Do not pick it in silence.

Write only facts the user stated and decisions the user accepted into the spec. The user's explicit requirements are settled facts. Record them in the current round even when other choices remain open. Do not write a recommendation, example, or possible answer as a settled contract, acceptance check, or glossary term before the user accepts it. Before you end a round, inspect the spec for unaccepted choices that you added and remove them.

If a lookup is still running, ask the frontier questions that do not depend on it. The questions that depend on it wait.

If the subject is software or a repository, read `references/security.md` before the first round.

## How a round looks

The first sentence names what blocks the work, except after a blanket yes.

Word each question so that "yes" accepts the recommended answer.

For one question, or for two, write prose. End each question with the recommended answer.

For three or more questions, write a numbered list. Each item is one question, then the recommended answer.

A blanket "yes" accepts every open recommendation in that round. "Q2: yes" accepts only that item. Silence accepts nothing.

If the user sends a blanket "yes", the next reply starts with the accepted choices. Use one sentence for each choice. Name what blocks the work after those choices. Then ask the new frontier.

If the user says the question is too fine, or that the scope drifted, narrow the tree. The user owns the scope.

"I do not know" is an answer. If the user cannot answer until they see a thing, stop that branch. Record that branch as blocked in the decision log. Do not keep rephrasing it.

If the frontier is still wide after two rounds, the plan covers several products. Ask the user to pick one part.

## When the frontier is empty

Stop when every branch is settled or blocked, and no assumption remains silent.

The reply has three parts. The first sentence says the frontier is empty. Then give the decision log. Then ask whether the log is the shared understanding.

Each log item names the choice and the check that will prove it. If the choice has no code check, write "no code check". A blocked branch stays in the log as blocked.

