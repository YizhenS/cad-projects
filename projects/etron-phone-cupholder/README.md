# Audi e-tron (2023) cupholder insert + phone/key pod

Remix of "2023 Audi E-Tron Cup Holder Tapered Version v2" (MakerWorld model 585346):
https://makerworld.com/en/models/585346. The base mesh is in `base/`.

## License
The original model is licensed **CC BY-NC** (Attribution-NonCommercial), and this remix
is shared under the same terms: credit the original, no commercial use (don't sell
prints or files). See `base/ATTRIBUTION.md`.

Build: `~/.claude/skills/parametric-3d-printing/.venv/bin/python model.py`
→ `build/etron-phone-cupholder/etron_phone_cupholder.stl`

## Frame
+X forward (dash), +Y left (driver side, LHD), Z up, Z=0 = bottom of the plug.
The pod is on +Y (left); the phone slot is at −X (rear, armrest end). If you turn the
part 180° in the bin, the pod moves to the right and the phone to the front.

## Base (measured from the 3MF)
| | mm |
|---|---|
| Overall | 198.12 × 83.82 × 171.45 |
| Upper body full width from | z = 70 |
| Plug half-width at z = 60 | 34.3 |
| Cup centers | x = ±49.53 |
| Original bore | Ø88.90 |
| Cup floors | z = 78.74 (−X), 74.93 (+X) |
| Side handle windows | x = cup ± 20, from z = 88.84 |

## Final design (2026-12-28, modeled, not printed yet)
Drawing: `exports/layout_v4.png`. Source: `console_outline.py` (outline measured in the car), `layout_v4.py` (openings).
The part itself: `final.py`; picture: `exports/preview_final.png`.

| | mm |
|---|---|
| Top outline | 221 x 162, follows the shifter-side trim with about 3 mm gap |
| Top height | z = 171.4 |
| Cups (2) | Ø80, centers x = ±41.5, y = 13.6 |
| Key/AirPods tray (dash end, driver side) | 117 x 43-50 |
| Phone/wallet pocket (armrest end, driver side) | 86 x 31-40 |
| Passenger-side slot | 178 x 17 (phone in its case is 14.8) |
| Underside of the top | z = 116; all five pockets 52 deep, closed 3 mm floors |
| Part in the bin | same as `exports/fit_lower.stl`, which fit |
| Construction | two pieces; two tongues hold the top, glued with epoxy, joint hidden under it |
| Material, finish | Bambu PETG Matte Baby Blue; top printed right side up and ironed |

## v2 design (superseded; its in-bin part is kept)
Only the original's tapered plug (below z = 70, hidden in the bin) is kept. Everything
above is rebuilt as one soft, closed body (Japandi: R14 corners, rounded rims, no side
windows) with a wing on the left that sits above the console.

| | mm |
|---|---|
| Overall | 198.1 × 143.8 × 171.4 |
| Cup bores (enclosed) | Ø80, for 75–78 mm cups |
| Wing | 56 wide, underside at z = 122 (bin 100 + charger plug 20 + 2), 45° gusset 15 |
| Right side above the rim | +4 (wall next to the cups is 5.9) |
| Phone slot (rear) | 86 × 18, 47 deep |
| Small-items tray (front) | 103 × 49 × 35 deep (key fob ~76 × 37, keychain 22–29; AirPods Pro case 60.6 × 45.2 × 21.7) |

## Car measurements (user)
- Bin depth ≈ 100; charger plug in the left channel needs +20 above that.
- Free width incl. the bin > 150.

## Print plan
1. Done: v2 shells, one-piece gauge, ruler and depth hook.
2. Done: thin top plate on the gauge.
3. Joint tests done; the joint gets glued with epoxy. Now: print `final_lower.3mf`, then `final_top.3mf`, see `HANDOFF.md`.
4. Then: `final_top.3mf` and `final_lower.3mf` in PETG Matte Baby Blue.

The STL files in `exports/` are v2 test shells, not a final part.

## Bambu Studio presets (P2S, 0.4 mm nozzle)
File → Import → Import Configs.
- `print/etron fit shells 0.24 P2S.json`: for the fit-test shells (no supports).
- `print/etron fit test 0.24 P2S.json`: full part, hollow, with supports (523 g / 9 h).

See `HANDOFF.md` for status and next steps.
