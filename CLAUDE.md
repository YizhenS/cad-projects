# cad-projects

Parametric CAD for 3D-printed projects (Bambu P2S). Use the `parametric-3d-printing` skill for all modeling work in this repo.

## Layout

- `lib/` — shared, reusable functions (fasteners, snap fits, MX switch cutouts, cable channels, tolerances, 3MF plates, fit tests).
- `projects/<project-name>/` — one folder per project: model source, a `README.md` with key dimensions and current status (see below), and exports.
- `FILAMENT.md` — filament at home. Check it before choosing a material or colour; update it when a spool is bought or finished.
- `build/` — generated STL/3MF/STEP; ignored by git. Commit only final exports into `projects/<name>/exports/`.

## Git workflow

Everything lives on `main`; no project or lib branches. Working on several projects at once was painful with one branch each.

1. Before starting: `git pull` on `main`.
2. Commit in small, working steps, prefixed with the project (`apple-watch-housing: ...`, `lib: ...`). Stage only the files for that project; don't sweep in other projects' half-done changes.
3. Push to `origin main` at the end of every work session and after any change that passes a fit test.
4. Shared code goes straight into `lib/` as soon as a second project could use it.

## Project docs: always leave a pickup point

Every project folder has a `README.md` (or a `HANDOFF.md` it links to) that lets us resume cold, often weeks later, after a test print. **Whenever we produce an artifact or anything is ready to print (fit test or final), update that doc before committing**, with:

- **Status line with date**, e.g. `## Status (2026-12-26): waiting on fit-test print`.
- **What to print**: file path(s) in `build/` or `exports/`, the command that rebuilds them, and slicer notes (material, brim, colours).
- **What to check on each piece** and **which parameter each result changes**, so the user can report back and we know what to edit.
- **Open measurements** still needed from the user.
- **Next steps** once results are in.

**Mark every fit-test piece with engraved ID dots** (1, 2, 3 ... per piece on the plate), and give the guide table a matching "Dots" column. Name the 3MF objects the same way (`1 dot - magnet gauge`). Put the dots on a top face where they don't touch the surfaces being tested. Make marks **raised, not engraved**, with `lib/marks.py`: dots 2 mm across, numbers 4 mm tall and bold, 0.6 mm high. Engraved 1.2 mm dots and 2.8 mm numbers were unreadable on the P2S.

When results come back, write them into the doc (what fit, what didn't, values chosen) before changing the model. Keep any Notion tracker in step with it.

## Projects

| Project | Folder | Tracker / pickup doc |
|---|---|---|
| Bedside lamps (JANBERRY tripod lamp + ESP32 + NeoRing-16 + MX switch) | `projects/bedside-lamps` | `README.md` + Notion: Personal Projects → 3D-printed bedside lamps → Lamp build tasks |
| Audi e-tron cupholder insert + phone/key pod | `projects/etron-phone-cupholder` | `README.md`, `HANDOFF.md` |
| Travel towel hanger | `projects/travel-towel-hanger` | `README.md` |
| Apple Watch housing (Series 7 45 mm pocket music player) | `projects/apple-watch-housing` | `README.md` |
| Photo plate (measure items from a photo) | `projects/photo-plate` | `README.md` |
| Cable clips (2.5 mm cable) | `projects/cable-clips` | `README.md` |
| Dining-table house (tissue box, trivets + coasters, salt & pepper) | `projects/table-house` | `README.md` |
