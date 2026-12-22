# Documentation index

| File | What it is |
|------|------------|
| `PRD.md` | What we are building, for whom, and how success is measured |
| `adr/` | Architecture decision records: one file per important decision |
| `devlog.md` | Dated engineering log: what was done, learned and what comes next |

## Conventions

**Decision records.** Write an ADR when a choice is costly to reverse or when someone will later ask "why this one?". Copy `adr/TEMPLATE.md`, number it with four digits (`0004-...`), and never renumber. To change a decision, write a new ADR and mark the old one "Superseded by ADR-NNNN". Include the alternatives you rejected and the evidence.

**Devlog.** Newest entry first, with a real date. Three short parts: Did, Learned, Next. Record failures too; they are the best interview stories.

**Requirements.** When the PRD changes, add a row to its document history saying what changed and why.

**Commit messages.** `type: summary in the imperative`, with a body that explains why. Types: `feat`, `fix`, `docs`, `test`, `eval`, `chore`, `refactor`. Mention the ADR number when a commit follows a decision.

**Learning notes.** Put notes in `docs/notes/<topic>.md`, named by topic (for example `tokens-and-context.md`). In your own words, with a short "what I would explain to an interviewer" section.

**Sources.** Every external fact in a document carries a link and the date you read it. Facts about libraries and models change; re-check before you rely on them.

**Private data.** Photos, keys and run outputs stay out of git.
