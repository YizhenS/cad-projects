# cad-projects

Parametric CAD for 3D-printed projects (Bambu P2S). Use the `parametric-3d-printing` skill for all modeling work in this repo.

## Layout

- `lib/` — shared, reusable functions (fasteners, snap fits, MX switch cutouts, cable channels, tolerances, etc.). Lives on `main`.
- `projects/<project-name>/` — one folder per project: model source, a `README.md` with key dimensions, and exports.
- `build/` — generated STL/3MF/STEP; ignored by git. Commit only final exports into `projects/<name>/exports/`.

## Branching rules

1. **Never commit project work directly to `main`.** Each project gets its own branch: `project/<project-name>` (e.g. `project/bedside-lamps`), created from the latest `main`.
2. **Push regularly.** Commit in small, working steps and `git push -u origin project/<name>` at the end of every work session, and after any change that passes a fit test.
3. **Common functions go to `main` early.** When a function is useful beyond one project, move it to `lib/` and land it on `main` through its own short branch `lib/<topic>` (branched from `main`, merged back as soon as it works). Then `git merge main` into active project branches so they pick it up. Don't wait for the project to finish.
4. **Merge the project when it's done.** When the project's Notion tasks are done (final prints fit and assembled), merge `project/<name>` into `main` with `git merge --no-ff`, push `main`, and keep the branch around for history.
5. Before starting work: `git fetch && git status`, make sure you're on the right branch, and merge `main` in if it moved.

## Projects

| Project | Branch | Tracker |
|---|---|---|
| Bedside lamps (JANBERRY tripod lamp + ESP32 + NeoRing-16 + MX switch) | `project/bedside-lamps` | Notion: Personal Projects → 3D-printed bedside lamps → Lamp build tasks |
| Apple Watch housing (Series 7 45 mm pocket music player) | `project/apple-watch-housing` | `projects/apple-watch-housing/README.md` |
