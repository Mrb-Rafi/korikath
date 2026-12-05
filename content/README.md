# Site content

Draft copy for the Korikath Knowledge website, one Markdown file per page or section. `python tools/build.py` turns them into the website.

## Conventions

- **Script keyword:** in a heading, the one word set in Pacifico with the green highlight line is wrapped in underscores, e.g. `# Our _projects_`. One per heading, placed last. Common words stay lowercase (`_knowledge_`); proper names keep their capitals (`_Korikath_`, `_ShoiUku_`). This overrides the design system's "keep it lowercase" rule (p. 07), which was inferred from examples that only used common words.
- **Script link:** a soft CTA written as `[view more →](url)`; a button CTA is written as `[[Button text]](url)`.
- **Callout:** a block quote starting `> **Callout:**`. One per page.
- **Eyebrow:** a short lowercase italic line just before a heading, e.g. `*flagship project*`. An italic line that starts with a capital is a small note instead.
- **Sections:** each `##` heading starts a section. Add `{.navy}` or `{.sand}` after it for a coloured band.
- **Cards:** two or more `###` headings inside one section become a grid of frame cards.
- **Stats:** a two-column table, or a list, whose first item is a bold number (`| **1,312** | maps |`).
- **`::projects`** inserts the project cards, built from each project's frontmatter (`order`, `art`, `summary`, `card_stats`, `type`).
- **Hero art:** `art:` in the frontmatter names an SVG under `assets/img/` (without `.svg`); `ribbon` is the home-page pattern.
- **Facts to check** are marked `<!-- CHECK: ... -->`. Comments never reach the built site.
- Sentence case, second person, no emoji (design system p. 09).

## Pages so far

| File | Page |
|---|---|
| `index.md` | Home |
| `licence.md` | Licence (CC BY-SA 4.0) |
| `projects/index.md` | Projects overview |
| `projects/project-korikath.md` | Project Korikath (flagship) |
| `projects/project-shoiuku.md` | Project ShoiUku (special project) |
| `projects/project-mowrossih.md` | Project Mowrossih (spin-off, maps) |
| `projects/project-shoili.md` | Project Shoili (spin-off, graphics and branding) |
| `projects/project-progga.md` | Project Progga (research programme) |
| `projects/project-koushol.md` | Project Koushol (technical development) |

## Sources

- Project Korikath figures: statistics dashboard, October 2026 (via `../portfolio/master-profile.md`, source R2) and Meta-Wiki `Project_Korikath/Report/2023`.
- Project ShoiUku figures: `../shoiuku_website/llms.txt` and `details.txt`; live site https://shoiuku.korikath.org/.
