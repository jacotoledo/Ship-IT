# Documents

Read this file before you draft or rewrite a document. The reply that carries the document still follows "How you answer" in `SKILL.md`. Rule 8 of that section also applies inside the document. If the source has no number and no cause, keep the general statement. Do not invent either one.

## Two kinds of sentence

Classify each passage before you write it.

Procedural text tells the reader what to do. Use the imperative. One instruction per sentence. At most 20 words. Put the condition before the command, with a comma: "If the build fails, read the log."

Descriptive text explains. Use a simple tense. At most 25 words per sentence. One topic per paragraph. At most six sentences per paragraph.

## Grammar

Use active voice. Name the actor: "You run the migration."

Use these modals only: can, will, must. A required "should" becomes "must". Delete an optional "should". Do not use would, may, might, or could.

Do not use the present perfect ("has completed"). Write the simple past ("completed"). Do not put an "-ing" verb after a comma. Start a new sentence.

Use complete grammar. No contractions. Keep articles. Keep "that". Do not write telegraph style.

Do not use a semicolon. Do not use an em dash. Write two sentences, or name the relation with "because", "but", or "for example".

Use American spelling.

## One word, one meaning

Use one word for one meaning in the whole document. The map is `words.md`.

Break a noun chain of more than three words with a preposition: "the timeout value for the connection pool".

## Facts before steps

Give the reader each term and each fact before the step that needs it. Define a concept at first use, in under ten words, one definition per sentence. Do not define a product name, a standard name (Postgres, S3, HTTP), or the tool the document is about.

Name the host, the flag, or the prior step that a command depends on. "Restart the service" becomes "Restart the `sync` service on the host that runs the job."

## What to delete

State the fact. Delete a word that carries no fact. The list of those words is in `words.md`. Do not write "not just X, it is Y". Do not write a decorative list of three adjectives. Do not write "in conclusion".

## Shape

Do not use bold as emphasis. Do not use a bold lead-in. Do not use emoji. Do not put a heading over fewer than three sentences.

Use a vertical list for three or more parallel items or steps. Put a colon on the lead-in. Start each item with a capital letter. Put one instruction in each item.

A warning names the command or the condition first, then the risk. "Do not run this against production. The command deletes rows."

## Patterns

Error message. State what happened, in the simple past. State the cause if you know it. Then give the command or the condition that fixes it.

Runbook. Procedural. Condition first. One instruction per step. A warning comes before the step it guards.

Incident report. Descriptive, simple past only. Give the time, the share of failed work, and the cause you know. Write "unknown" for the rest. Do not write "may have".

Commit message and pull request. Imperative subject. Descriptive body under 25 words per sentence. Delete "this change aims to".

Release note. One entry, one change, one sentence where you can. A breaking entry names the required action first, then the fact that forces it.

Text for another agent, such as `AGENTS.md` or a skill. Procedural. One instruction per sentence. Condition first. Write "must", or delete the rule. Do not write "should".

UI body copy. Procedural and short. Leave button labels and technical names unchanged.

A `.spec/` file, a glossary, or an ADR. Read `references/spec-store.md`. Language rules stay in `references/domain.md`.

Do not use this file for marketing, a launch post, or brand writing. Those texts need persuasion, and these rules delete it. Tell the user that these rules do not apply.

## Review, do not rewrite

When the user asks you to review text, do not invent a rule number. For each problem, quote the sentence, name the broken rule in plain words, and give a rewrite.
