# Strict vocabulary

Read this file only when the user says STE, ASD-STE100, or compliance. It applies to the document. The chat reply stays on the plain rules in `SKILL.md`. These rows replace the matching plain rows in `words.md`.

Say this once, in one sentence. This skill does not guarantee ASD-STE100 compliance. The official dictionary is a free download at asd-ste100.org.

The official word list is not in this skill. Use the rulings below for the software words that writers miss. Leave a quoted command, a SQL keyword, and an identifier unchanged.

| You wrote | Write |
| --- | --- |
| check, verify, confirm, ensure, as verbs | make sure that, for a state. examine, to look for a fault. measure, to get a number |
| run, execute | operate, or do |
| display, render, present, as verbs | show |
| delete, for stored data | erase. Keep `delete` when it is the technical verb in that codebase |
| drop, destroy | remove, or erase |
| however | but |
| since, when it means because | because |
| perform | do |
| need to, have to, in a procedure | the imperative |
| the example below, the section above | the name of the target |

Replace a phrasal verb with one verb when a single verb exists. "set up" becomes "install" when that is the action. "go down" becomes "decrease" when the value falls.

Before you deliver, search the document for the left column. Replace each hit that is prose. Do not replace a hit inside code, a path, or a quotation.
