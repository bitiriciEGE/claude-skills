---
name: ekip-skill
description: Creates a new skill, or improves existing skills, with a team of models. Claude coordinates and sets the main headings, ChatGPT expands them as creative director, Gemini researches similar skills, libraries and user opinions on the web and GitHub, DeepSeek writes the files, and the user approves. Use only when the user says "build a skill with the team", "team skill" or "improve the skills with the team".
---

# Creating and improving skills, team mode

First read and apply `../ekip-ortak/CORE.md` (roles, language, bridge workflow, DeepSeek rules, writing and reporting).
This skill adds only the following. If a `skill-creator` skill is installed, read it too for the writing rules. The basics:
frontmatter, a description that triggers well, short and clear instructions, and `scripts/` or `references/` where needed.

## When

Only when the user explicitly asks for a new skill or an improvement with the team. For improvements, the differences under
[Improvement round](#improvement-round) apply. For a normal skill request, work alone.
If Gemini or ChatGPT cannot be reached in the check of core §1, ask the user. If they say "alone", go on without them.

## Roles

| Who | What it does | When · how many calls |
|---|---|---|
| Claude (active brain, coordinator) | Clarifies the goal, sets the main headings (for improvements: the main features that can be improved), writes the research questions, carries messages, reviews the draft, writes to disk | Always |
| ChatGPT (`worker`, creative director) | Expands the headings into subheadings, lists its own research questions, then updates the outline with the research | 2 calls: C1 expansion, C2 update |
| Gemini (`researcher`) | Finds similar skills that people use on the web and GitHub: what they do, what users say, what could be added to our skill and its libraries. Returns a report with sources | 1 call (1 per group in an improvement round), with Claude's and ChatGPT's questions together |
| DeepSeek (`deepseek_worker`) | Writes the final `SKILL.md` and additional files from the approved outline | `produce`, 1 subtask per file |
| User | Approves the main headings and the final draft | 2 approval points |

**Bridge limit:** if the bridge allows it, ChatGPT may give Gemini **at most 1** research task during C1 (standard tier, 150 s).
All other questions go to Gemini through Claude, and both get the report. Sub-agents are read-only. Only Claude puts the final
file in place.

IDs: `job_id` = `<YYYYMMDD>-ekip-skill-<skill-name>`. Working folder `<JOB>` = `<AI_HUB>/jobs/<job_id>/`.
DeepSeek inputs go into `<AI_HUB>/deepseek-worker/input/<job_id>/`.

## Flow

1. **Goal (Claude).** Learn from the user the skill's name (kebab-case), what it is for, when it triggers, its input and its output.
   Ask at most 3 questions if something is unclear. Write it to `<JOB>/00_goal.md`.
2. **Main headings (Claude).** Write 4 to 8 main headings with a one-sentence purpose each, and your own research questions for
   Gemini (at most 5). `<JOB>/01_headings.md`.
   **Approval 1:** show the main headings to the user and update them if the user changes something.
3. **C1, ChatGPT expansion.**
   `delegate_task("worker", <task>, context_files=[00_goal.md, 01_headings.md], tier="standart", background=true)`
   > You are the creative director. Read the attached skill goal and main headings. Expand each heading into 2 to 5 subheadings
   > with a one-sentence content note each. If a main heading is missing, propose it and say why.
   > Then list at most 5 questions that need web research (similar skills, good examples, pitfalls). You may ask Gemini the most
   > important one yourself, once, with `delegate_task("researcher", ..., tier="standart")`; add the answer with its source.
   > Return only the Markdown outline and the remaining questions.
   Save the result as `<JOB>/02_outline_chatgpt.md`.
4. **Gemini research (one call).** Merge Claude's and ChatGPT's questions and remove duplicates.
   `delegate_task("researcher", <task>, context_files=[00_goal.md, 02_outline_chatgpt.md], tier="standart", background=true)`
   > Search the web. Find existing skills similar to this one (first github.com/anthropics/skills, official documentation and
   > widely used open GitHub repositories). Answer every question with a source URL. For each similar skill: name, URL, licence,
   > last update, what it does well, what users praise and why they complain (issues, forums, comments, with source). Then list
   > concrete items that could be added to our skill and its library (animation styles, props, templates, scripts).
   > Do not invent anything; write "not found". At most 60 lines.
   Save the result as `<JOB>/03_research_gemini.md`. Open the URL yourself for any important claim.
5. **C2, ChatGPT update.** Give ChatGPT the Gemini report and the outline:
   `delegate_task("worker", <task>, context_files=[02_outline_chatgpt.md, 03_research_gemini.md], tier="standart", background=true)`
   > Update the outline using the research report. Add the ideas worth taking to the matching subheading and remove subheadings
   > that are not needed. End with a short list of changes. Return only the updated outline.
   Claude reviews the result: does it fit the goal, does it repeat itself, is anything out of scope? Write each decision as one line
   in `<JOB>/decisions.md`. The final outline is `<JOB>/04_outline_final.md`.
6. **DeepSeek writes.** Copy `00_goal.md`, `03_research_gemini.md` and `04_outline_final.md` to
   `<AI_HUB>/deepseek-worker/input/<job_id>/`. Call `produce` with a separate `subtask_id` for each file
   (`skill-md`, `ref-<name>`, `script-<name>`):
   > task: "Write SKILL.md for <skill-name> following 04_outline_final.md. Language: <language the user wants>."
   > acceptance_criteria: "The YAML frontmatter holds only name and description; name = <skill-name>; the description says in one
   > paragraph what it does and when it triggers; every heading of the outline is there and no other; at most 500 lines;
   > no invented tool, path or command."
   Open the artifact named in the receipt and check it against the criteria. If the DeepSeek call fails, Claude writes that file
   and says so in the report (do not call the same subtask again under a new ID).
7. **Approval 2.** Put the draft in `<JOB>/draft/<skill-name>/` and show the user the file list and the SKILL.md.
   On approval, copy it to `../<skill-name>/`. If an existing skill would be overwritten, show the diff first and move the old
   version to `_TO_DELETE/`. Then check in a new session that the skill is listed and triggers.

## Improvement round

The flow above also applies to improving existing skills, with these differences:

- **Inventory (step 1).** Read the SKILL.md and library files of the skills concerned. For each skill, write to `00_goal.md` what it does,
  its known gaps and the user's feedback on it. `job_id` = `<YYYYMMDD>-ekip-skill-improvement`. With many skills, form at most 3 groups.
- **Main headings (step 2)** are the main features that can be improved: "which skill cannot do what, and what would have to be added".
- **Library first.** Grow the library (styles, movements, props, openings, example notebook) before you write a new rule. Examples
  sent by the user are a toolbox, not something to copy. A different colour alone is not a new style.
- **Code and libraries from outside:** Claude opens the repository and checks its licence and last update. Installing needs separate approval.
- **Delete, merge, split:** in every round, list skills that overlap, are unused or do too much in one table (skill, proposal, reason,
  what is lost). Nothing is applied until the user approves each item; removed skills go to `_TO_DELETE/`.
- **Trial.** Try every changed skill on at least one real input. If you did not, the report says "not tried".
- Third-party skills are not edited by hand; suggest the new version if there is one.

## Delivery and final report

- Delivery: `../<skill-name>/SKILL.md` and any additional files; working files under `<JOB>/`.
- Report, one line per role: Claude (headings, review), ChatGPT (C1, C2), Gemini (how many sources, fallback or not),
  DeepSeek (which files, skipped or not). Name the source of content from another model.
