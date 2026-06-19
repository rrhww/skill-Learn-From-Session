# Learn From Session Implementation Plan

## Goal

Ship a cross-platform Agent Skill that turns a completed coding episode into an HTML-first learning workbook. The initial workbook must promote active recall, preserve the distinction between observed evidence and reconstruction, and remain useful offline without JavaScript.

## Deliverables

1. A standards-compliant `learn-from-session/SKILL.md` with only `name` and `description` in frontmatter.
2. Progressive-disclosure references for episode selection, teaching behavior, and evaluation.
3. A deterministic Python renderer that converts a structured JSON workbook into a standalone HTML file.
4. An accessible, responsive, print-friendly HTML asset with delayed answer disclosure and answer-copy controls.
5. Representative debugging and design fixtures.
6. Automated contract, renderer, security, and offline-output tests.
7. Repository-level usage documentation without adding auxiliary documentation inside the Skill folder.

## Data Contract

The renderer accepts one JSON object with these required top-level fields:

- `title`, `topic`, `date`, `estimated_minutes`, `stage`
- `outcomes`: non-empty string list
- `events`: non-empty list of event objects
- `focus`: selected episode content
- `mastery`: status and evidence
- `checklist`: reusable action list

`stage` is `workbook` or `final`. Initial `workbook` output must cap mastery at `exposed`; `final` output can use `explained`, `transferred`, or `independent` only when evidence is supplied.

Trace items use `evidence`, `reconstruction`, or `recommendation`. The renderer rejects unknown labels so hindsight reconstruction cannot silently appear as observed evidence.

## TDD Sequence

1. Write tests for required files, Skill frontmatter, and reference links. Confirm failure while the scaffold still contains TODOs.
2. Write renderer tests for required-field validation, mastery rules, escaping, offline output, semantic structure, answer disclosure, and output path creation. Confirm failure because the renderer module does not exist.
3. Implement the renderer and HTML template until renderer tests pass.
4. Replace the Skill scaffold and add references until contract tests pass.
5. Render the debugging fixture and inspect the generated HTML structurally and visually.
6. Run the official Skill validator and the complete test suite.

## HTML Acceptance Checks

- No remote scripts, stylesheets, fonts, images, or network requests.
- One `h1`, ordered heading hierarchy, labelled textareas, visible focus styles, and keyboard-operable buttons.
- Native `<details>` disclosure keeps reference answers collapsed before the learner acts.
- Core teaching content is present in the HTML source and remains readable when JavaScript is disabled.
- CSS includes mobile layout, `prefers-color-scheme`, `prefers-reduced-motion`, and print rules.
- User-controlled content is HTML-escaped, including strings that contain closing script tags.
- The copy action has a non-JavaScript fallback explanation.

## Verification

Run:

```powershell
python -m unittest discover -s tests -v
python learn-from-session/scripts/render_workbook.py tests/fixtures/debug-session.json --output work/debug-session.html
python C:/Users/whq/.codex/skills/.system/skill-creator/scripts/quick_validate.py learn-from-session
```

Then inspect the rendered page at 375px and desktop width, with JavaScript enabled and disabled.
