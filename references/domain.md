# Domain files

Read this file only for `/grill-with-docs`. The interview rules stay in `references/grill.md`.

The language home and each ADR are documents. Read `references/documents.md` and `references/words.md` before you write them. Read `references/strict.md` when `SKILL.md` says to. Read `references/spec-store.md` for the path and the edit.

If the current directory is not a project the user wants edited, stop. Name that block. Ask before you create a file.

## Where a record goes

`references/spec-store.md` names the path. This file names what belongs in the language home, and what qualifies as an ADR.

If the user asks you to shorten the language, delete implementation detail and stray decisions first.

## During the interview

Do not treat an issue tracker as a source you already searched.

If the user says a name was settled elsewhere, use that settlement. Do not reopen it.

If the user uses a word that conflicts with the glossary, say so in that round. Ask which meaning stands. Do not pick.

If one word covers two ideas, propose one term for this idea. Wait for the user to accept it. Put the rejected word on the Avoid line.

When the user describes a boundary between two terms, test it with one concrete case. Put that case in the frontier.

When the user states a behavior, read the code. If the code disagrees, ask which one stands. Do not pick.

When a term is settled, write it to the language home before the next question. Do not batch terms at the end.

## Glossary

The language home is the glossary. It holds vocabulary only. Do not put a behavior, a plan, or an implementation detail in it.

Add a term only when it is specific to this project. Leave out a general programming word.

One or two sentences say what the term is. Do not say what the system does with it.

For one term, or for two, write a short paragraph each. For three or more, use a list.

Each entry has this shape:

Order. A request from a customer to buy one or more items. Avoid: purchase, transaction.

## ADR

An ADR is a short record of one decision.

Offer an ADR only when all three gates are true:

1. The choice is hard to reverse.
2. A later reader will be surprised without the context.
3. There was a real other option, and you rejected it for a named reason.

If a gate fails, name the failed gate. Do not record it.

Record it only after the user accepts the offer. Treat an accepted recommendation as acceptance of the offer. Follow the `decide` rule in `references/spec-store.md`.

The decision names the choice. The reason names why the other option lost. Put a rejected option in the reason when that option matters.
