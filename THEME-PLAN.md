# Theme branch plan (do not push; the coordinator merges and pushes)

Goal: dark themes for Bloodsheet. Themes: `white` (current, default), `dark`,
`midnight`, `amoled`, `grey`. User switches via the View ribbon tab (a theme
picker) and it persists to `~/.config/bloodsheet/theme` (read at startup, if the
file is missing use white). Keep start-up cost tiny: read the file only once,
after the first frame if that is what it takes.

## Design (follow exactly so the branches fit together)

New file `src/theme.blood`, namespace `ui`:

```
/// The UI palette. One per theme; every drawing colour comes from here or the
/// theme's lookup fns. Workbook content (cell fills, fonts, formula REFS,
/// PALETTE) never changes with the theme.
@derive(Copy)
pub struct Theme {
    bg: u32          // frame / ribbon / status bar background   (BACK)
    sheet: u32       // grid paper background                    (white in white theme)
    ink: u32         // main text
    dim: u32         // secondary text
    line: u32        // hairlines and box borders
    head: u32        // column/row header background
    head_on: u32     // selected header background
    head_ink: u32    // header text
    panel: u32       // combo/field/button fill (white in white theme)
    panel_line: u32
    hover: u32       // hover background
    on: u32          // selected ribbon item background
    on_ink: u32      // selected ribbon item text
    accent: u32      // GREEN: save button, active tab underline, selection border
    accent_hover: u32
    accent_ink: u32  // text on accent
    scrollbar: u32
    scrollbar_on: u32
    float: u32       // popup/dialog fill
    float_line: u32
    sep: u32         // separators inside the ribbon
    bar: u32         // status bar + scrollbar track
}
```

Lookup fns on `Pen` (or free fns taking Theme), mirroring the pen constants:

- `pub fn theme() -> Theme` — from `a`/globals; expose the chosen Theme on App
  as `a.th` so `p`-less draw sites can reach it.
- Keep the old constants working where practical by making them read from the
  active theme at draw time is NOT possible (they are consts) — so instead:
  replace every hard-coded UI colour in the drawing code with a theme field or
  lookup. The lookup helpers:

```
pub fn ui_ink(t: Theme) -> u32          // was INK
pub fn ui_dim(t: Theme) -> u32          // was DIM
pub fn ui_line(t: Theme) -> u32         // was LINE
pub fn ui_hover(t: Theme) -> u32        // was HOVER
pub fn ui_back(t: Theme) -> u32         // was BACK
```

Simplest workable approach: add `th: Theme = Theme.white()` to `App`, and in
each drawing site use `a.th.X` / helper fns instead of the literal. The
`pen.blood` constants stay for the white theme defaults and for the Theme
struct definitions.

## Theme values (use these)

- white: exactly today's colours (INK 0x242424, DIM 0x707070, LINE 0xd1d1d1,
  BACK 0xf3f2f1, HOVER 0xe8e8e8, sheet 0xffffff, GREEN 0x107c41, on 0xd5ebdf,
  on_ink 0x0b5a2f, head 0xf0f0f0, head_on 0xcaead8, head_ink INK,
  panel 0xffffff, panel_line LINE, accent_hover 0x0e6b38, accent_ink 0xffffff,
  scrollbar 0xb4b4b4, scrollbar_on 0x7a7a7a, float 0xffffff, float_line 0xc8c8c8,
  sep 0xe1e1e1, bar 0xf7f7f7, GRIDLINE 0xe1e1e1).
- dark: bg 0x1e1f22, sheet 0x26272b, ink 0xe8e8e8, dim 0x9a9aa0,
  line 0x3a3b40, head 0x2b2c31, head_on 0x1d4a33, head_ink 0xe8e8e8,
  panel 0x2b2c31, panel_line 0x4a4b52, hover 0x33343a, on 0x1d4a33,
  on_ink 0x7fd6a4, accent 0x2ea043, accent_hover 0x3fb454, accent_ink 0xffffff,
  scrollbar 0x4a4b52, scrollbar_on 0x6a6b72, float 0x2b2c31, float_line 0x4a4b52,
  sep 0x3a3b40, bar 0x232427, GRIDLINE 0x33343a.
- midnight: cooler, bluer: bg 0x141821, sheet 0x1a1f2b, ink 0xdde3ee,
  dim 0x8b93a5, line 0x2b3242, head 0x202634, head_on 0x1d3a5c,
  head_ink 0xdde3ee, panel 0x202634, panel_line 0x39415a, hover 0x252c3d,
  on 0x1d3a5c, on_ink 0x9ec7ff, accent 0x3d8bfd, accent_hover 0x5b9dfc,
  accent_ink 0x0b1220, scrollbar 0x39415a, scrollbar_on 0x556080,
  float 0x202634, float_line 0x39415a, sep 0x2b3242, bar 0x171c26,
  GRIDLINE 0x273041.
- amoled: pure black: bg 0x000000, sheet 0x000000, ink 0xe6e6e6, dim 0x8a8a8a,
  line 0x2a2a2a, head 0x111111, head_on 0x0e3d24, head_ink 0xe6e6e6,
  panel 0x111111, panel_line 0x333333, hover 0x1a1a1a, on 0x0e3d24,
  on_ink 0x57d18a, accent 0x2ea043, accent_hover 0x3fb454, accent_ink 0xffffff,
  scrollbar 0x2a2a2a, scrollbar_on 0x4a4a4a, float 0x111111, float_line 0x333333,
  sep 0x222222, bar 0x050505, GRIDLINE 0x1e1e1e.
- grey: neutral, lighter than dark: bg 0x3c3f44, sheet 0x4a4d52,
  ink 0xf0f0f0, dim 0xb0b3b8, line 0x5a5d63, head 0x44474c, head_on 0x2f5c43,
  head_ink 0xf0f0f0, panel 0x44474c, panel_line 0x66696f, hover 0x54575d,
  on 0x2f5c43, on_ink 0x9fe0bb, accent 0x2ea043, accent_hover 0x3fb454,
  accent_ink 0xffffff, scrollbar 0x66696f, scrollbar_on 0x8a8d93,
  float 0x44474c, float_line 0x66696f, sep 0x5a5d63, bar 0x383b40,
  GRIDLINE 0x54575d.

## Rules

## Unit split (follow this exactly)

- **Branch A — core + chrome + icons** (one worker, files: `src/theme.blood` (new),
  `src/pen.blood`, `src/chrome.blood`, `src/loop.blood`, `src/icon.blood`,
  `src/app.blood`, `src/cmd.blood`, `src/act.blood`, `src/main.blood`):
  Theme struct + the five themes + load/save `~/.config/bloodsheet/theme` +
  `a.th` field on App + `Theme` commands (`.ThemeMenu`, `.SetTheme` with `n` =
  theme index) + picker in the View ribbon tab + every UI literal in
  chrome/loop/pen/app to theme fields. Icon tinting: in `Pen.icon_in`, when
  `color == PLAIN`, remap layer colours for dark themes: `0x424242` (the
  default stroke) becomes `a.th.ink`-family light (`0xd0d0d0` on dark/midnight/
  grey, `0xe6e6e6` on amoled — put `icon_ink` in Theme); other baked colours
  stay. The bake cache key must include the theme so switching re-bakes.
- **Branch B — grid + cell + sheet chrome** (one worker, files: `src/grid.blood`,
  `src/cell.blood`, `src/edit.blood`): grid paper, GRIDLINE, HEAD, HEAD_ON,
  header text, freeze borders, scrollbars, sheet tabs, formula-bar cell
  preview (edit.blood line ~254: default cell fill on screen becomes
  `th.sheet`), selection handle square (line ~276) to `th.float`. Do NOT touch
  REFS (line 7), user Look fills, GREEN selection tints.
- **Branch C — popup + box + dialogs** (one worker, files: `src/popup.blood`,
  `src/box.blood`): menus, popups, dialogs, find/replace boxes, colour palette
  popup chrome (the PALETTE swatches themselves stay), checkboxes, buttons —
  all `0xffffff`/`0xe3e3e3`/`0xd5ebdf`/scrollbar literals to theme fields.

All three workers add their file changes only; nobody edits another's files.
Branch A owns `src/theme.blood` and creates it first — B and C read it but
never write it. If B or C need a Theme field that A has not defined yet, use
the field list from this plan as-is (it is final).

- Do NOT touch: cell/user content colours (Look.fill, Look.color, REFS in
  grid.blood line 7, PALETTE in cmd.blood and xlsx.blood, numfmt.blood names,
  font rendering of user text — user text keeps its own colour; only the
  default "no colour set" text colour follows the theme ink on the sheet
  background).
- Selection fill tint (0x107c41 tints in grid.blood) stays green in all themes
  except midnight/amoled may use their accent; simplest: keep GREEN tints.
- The white theme must be pixel-identical to today. Verify: run
  `python3 tests/ui.py ./bloodsheet` with the binary built from this branch;
  it must pass unchanged (it drives the default white theme).
- `blood check` and `blood test` must pass before you finish.
- Start-up cost matters: theme read = one small file read at startup only.
- Commit in small steps with plain messages, no AI attribution, no
  Co-Authored-By. Branch name is already checked out for you. Do NOT push.
- Read AGENTS.md and SWARM.md in the repo root first.