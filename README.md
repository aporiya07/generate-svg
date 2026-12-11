# generate-svg

An agent skill for Claude Code (and other agents that read `SKILL.md` skills) that creates, edits, animates, and validates SVG graphics: icons, logos, diagrams, banners, pixel-art scenes, loaders, and animated SVGs for GitHub READMEs and websites.

<p align="center">
  <img src="assets/looping-scene.svg" width="640" alt="Signal station: a courier travels from the inbox to the archive and back on a 24-second loop">
</p>

<p align="center"><sub>The bundled 24-second loop template, rendered as an image embed. It is plain SVG and CSS, with no JavaScript.</sub></p>

## What it does

- **Draws the static scene first.** The skill sets up a meaningful `viewBox`, named groups for moving parts, and an accessible name before any animation goes in.
- **Picks the animation method for where the SVG will be shown.** README and `<img>` embeds get CSS `@keyframes` or native SVG animation inside the file. Interactive web UI gets inline SVG that uses the project's own CSS or JavaScript.
- **Keeps long loops in sync.** It plans beats in seconds and converts them to keyframe percentages (`100 × time / duration`), so every track shares one timeline and the loop joins up cleanly.
- **Respects reduced motion.** Every animated file keeps a readable static state for `prefers-reduced-motion`.
- **Validates the real file.** A bundled checker catches problems that break image embeds, and a preview tool freezes exact frames so you can check them.

## Install

### Claude Code

Clone the repo into your personal skills folder:

```bash
git clone https://github.com/aporiya07/generate-svg.git ~/.claude/skills/generate-svg
```

On Windows (PowerShell):

```powershell
git clone https://github.com/aporiya07/generate-svg.git "$env:USERPROFILE\.claude\skills\generate-svg"
```

To use it in one project only, clone it into that project's `.claude/skills/generate-svg` instead. Start a new Claude Code session afterwards. The skill loads on its own when a task involves SVG work, and you can also call it by name with `/generate-svg`.

### Other agents

Copy the folder wherever your agent loads skills from, keeping `SKILL.md`, `references/`, `scripts/` and `assets/` together so the relative links work. `agents/openai.yaml` holds display metadata for OpenAI Codex.

## Usage

Ask for a graphic in plain language:

> Make an animated SVG banner for my README: a rocket launches, the project name fades in, and it loops every 12 seconds.

> Turn `logo.svg` into a version where the outline draws itself on, and keep a static fallback for reduced motion.

> Create a pixel-art scene of a cat walking across a rooftop at night, 640×240, for GitHub.

The agent delivers the editable `.svg`. Where it helps, it also gives you the embed snippet and the loop length.

## Bundled tools

Both scripts need only Python 3. Run them from the skill folder.

### `scripts/check_svg.py`: validator

```bash
python3 scripts/check_svg.py art.svg --image --animated
```

| Kind | What it checks |
| --- | --- |
| Problem (exit code 1) | Root element and namespace, valid `viewBox`, duplicate IDs, missing `#id` references (including `url(#…)` and `aria-labelledby`) |
| Problem, with `--image` | Scripts or event handlers, `@import` or `xml-stylesheet`, external resources that image mode would block |
| Problem, with `--animated` | No CSS animation and no `<animate>`, `<animateMotion>`, `<animateTransform>` or `<set>` found |
| Warning | No accessible name (`<title>`, `aria-label`, `aria-labelledby`, or `aria-hidden="true"`), CSS animation without a `prefers-reduced-motion` rule, native animation that reduced-motion CSS cannot stop |

### `scripts/make_preview.py`: frame preview

```bash
python3 scripts/make_preview.py art.svg --width 640px
```

This writes `art.preview.html`, which shows the SVG twice: as an `<img>` (the real embed, playing normally) and as an inline copy. Add `?t=SECONDS` to the URL to freeze the inline copy at that moment, which makes it easy to screenshot the opening, each beat, and the loop wraparound:

```bash
npx playwright screenshot "http://localhost:8000/art.preview.html?t=7" frame-7.png
```

The freeze works for CSS animations (through the Web Animations API) and for native SVG animation (`pauseAnimations()` and `setCurrentTime()`).

## Repository layout

```
generate-svg/
├── SKILL.md                        # The skill: workflow the agent follows
├── references/
│   └── animation-patterns.md       # Image mode, long loops, draw-on, frame checks, SVGO, light/dark
├── scripts/
│   ├── check_svg.py                # Structural and embed validator
│   └── make_preview.py             # Preview page with ?t= frame seeking
├── assets/
│   ├── looping-scene.svg           # 24-second loop template to adapt
│   └── icon.svg                    # Skill icon
└── agents/
    └── openai.yaml                 # Codex display metadata
```

## How it compares

Several SVG animation skills already exist, and this one draws on ideas from them: frame seeking for verification, `pathLength` draw-on, and SVGO settings that keep animations intact. It differs in these ways:

- **Accurate image-mode guidance.** CSS `@keyframes` inside the SVG do run in an `<img>` embed. Some skills claim that only SMIL works there, which steers agents toward a harder approach.
- **Long-scene timing.** It includes a storyboard method and a working 24-second template, rather than only short one-off effects.
- **Machine checks.** The validator and the frame preview let the agent prove the file works instead of assuming it does.
- **A short workflow.** `SKILL.md` stays small and loads detailed reference material only when a task needs it.
