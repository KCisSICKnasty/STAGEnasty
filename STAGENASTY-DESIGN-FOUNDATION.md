# STAGEnasty â€” Design Foundation (focus pass 2026-11-09)

**Superseding direction (KC, 2026-11-09):** STAGEnasty uses an independent external renderer and has no Lightbox dependency. The earlier reuse and engine-injection proposals below are historical. See `docs/STANDALONE-SCREENSHOT-SCOPE.md` for the current plan.

**Status:** design/planning foundation only. No game launched, no GUI controlled, no files deleted/moved outside normal docs. `changes_not_implemented` remains true for the full product.

## Name / location
- **Project name (KC):** **STAGEnasty**.
- **Working folder:** `D:\Claude\stageright` (existing legacy folder name; contains `design\intake-2026-10-28\intake.json` and `user-brief.txt`). Renaming the directory is a separate, reference-checked action - not done in this pass.
- **Checklist:** currently listed as priority 35 under the legacy label in `Working Notes/Suite Expansion/CURRENT-CHECKLIST.json`. **KC directive 2026-11-09:** STAGEnasty moves to the front. **KC directive 2026-11-09:** Ambitious saved for last, before CURATEnasty/MERGEnasty (third from last). **Exact checklist reorder/rename not saved** pending KC confirmation.

## Sources read
- `stageright\design\intake-2026-10-28\user-brief.txt` (KC/Google design brief retained)
- `stageright\design\intake-2026-10-28\intake.json` (deferred behind FCOMiC at intake time)
- `Working Notes\Suite Expansion\STAGENASTY-INTAKE-2026-10-31.md` (authoritative judgment notes)
- `F:\Claude\Sources\FO4 Lightbox 1.1.0 109801 1.1.0 2026-10-11T06-16Z gXceq1dR4\FO4 Lightbox\tools\capture.py` (headless render/capture pipeline)
- Local Lightbox-derived copies exist under `D:\Claude\appliance weapons\build\pressure-washer\lightbox-local\tools\capture.py` and `D:\Claude\gloss\build\...\lightbox\capture.py` (project-specific variants; treat as references, not canonical STAGEnasty code).

## Authoritative judgment (from 2026-10-31 intake)
- External studio composer: arrange characters, armor/weapons, poses, lighting rigs, exact camera positions in a lightweight external view; hand locked composition to an automated minimal game session (dedicated void cell, inject scene, hide UI, high-resolution screenshot).
- Parse skeletons, morphs, BGSM materials, meshes, textures for the composer.
- Part of SICKnasty Suite; work out of `D:\Claude` (projects) and `F:\Claude` (storage); hand off cleanly with MERGEnasty/CURATEnasty.
- **Do not adopt â€œnever use GLOSSâ€.** GLOSS is KCâ€™s mod.
- **No â€œToolzâ€.** Harmless naming rule.
- **Perks never reference or require powers** (Ambitious rule) â€” relevant if any suite integration appears later; not a STAGEnasty core feature.
- **No absolute backward/forward compatibility promise.** Target OG/NG/AE where feasible and verify each.
- **IAF/Workshop Framework/HUDFramework:** optional integrations only; adding as requirements needs KC OK.
- **Prefer building our own handlers over new masters/dependencies.**
- **Starting point:** FO4 Lightbox already does external render side (`tools/capture.py`: headless browser capture, lighting presets/cameras/poses/worn items, armor/variant resolution, manifest/warnings). STAGEnasty can grow from that for the composer. **In-game capture path is new work** (void cell, F4SE or console automation, UI hide, screenshot) and **running the game needs KCâ€™s go-ahead**.
- **No game launches or GUI control without KC asking.**

## FO4 Lightbox capability baseline (from `capture.py`, 1.1.0 source)
Lightbox already provides a local server + headless Edge/Chrome capture workflow:
- Inputs: `--nif` (Data path), `--file` (disk NIF), or `--armor` (ARMO EditorID/FormID) with `--variant`, `--sex`, `--ground`.
- Reference body/outfit: `--ref m|f|none`, `--suit` / `--outfit vault|leathers|radstag`.
- Pose/cameras/lighting: `--pose auto|bind|clip id`, cameras (`front/back/left/right/three/threefront/top/below/belowfront`), lighting presets + `WEATHER@HOUR`.
- Framing/output: `--frame item|body`, `--size`, `--ss`, PNGs + contact sheet + manifest (GPU, armature/models/material swaps, warnings, luminance/blown/crushed metrics).
- Automation pattern: starts its own Lightbox server on a free port, opens `/?capture=<base64 spec>`, waits for `<name>_manifest.json`, cleans up browser/server it started.

**Gap vs STAGEnasty brief:** The brief asks for a full visual drag-and-drop 3D composer (BA2 linking, transform handles, HKX splicing/bone sliders/morphs, virtual lights/camera rig, MO2 VFS/profile sync, one-click boot/injection, hot-reload). Lightbox covers **render/capture of models/scenes** but not the full interactive authoring studio described. STAGEnasty should grow from Lightbox where practical, but the â€œexternal studio composerâ€ and â€œinstant-engine injectionâ€ are larger, phased deliverables.

## Phased roadmap (proposed, evidence-based)

### Phase 0 â€” Foundation (can proceed without game/GUI automation)
1. **Canonicalize project identity:** decide folder rename `stageright` â†’ `STAGEnasty` only after reference scan; update intake/checklist/project docs; keep git/history clean.
2. **Vendor/reference strategy:** copy or reference FO4 Lightbox 1.1.0 as a pinned upstream source under `F:\Claude\Sources` (already present) and/or a documented local vendor path; never modify upstream in place without a clear patch record (Pressure Washer used `lightbox-local\LOCAL-PATCH.md` pattern â€” good precedent).
3. **Scene spec schema:** define a STAGEnasty composition JSON (actors/NPC refs or armor/body assemblies, skeleton/pose refs, morph/expression values, prop meshes, transforms, lights, camera, environment/cell/profile metadata, asset provenance). Make it exportable to: (a) Lightbox capture spec(s), (b) future in-game injection script/void-cell payload.
4. **Asset index design (read-only):** plan an indexer for BA2/loose Data, NIF/BGSM/material swaps, HKX/pose sources, plugin record refs (ARMO/WEAP/NPC_/RACE where relevant). MO2 VFS integration is a separate adapter (must run under MO2 or understand its virtualized view; do not assume direct `Data` access).
5. **Permissions/provenance:** every parsed asset keeps source mod/archive/plugin and permission state. No redistributed assets shipped without clearance.

### Phase 1 â€” Composer MVP (external, no game required)
1. Reuse/extend Lightbox rendering path for preview thumbnails and composed previews where feasible.
2. Implement scene graph + transforms + camera/light controls in the STAGEnasty app UI (technology choice pending KC/architecture decision; prefer minimal dependencies).
3. HKX/morph/bone editing: start read/preview; full rigging sliders require careful engine-format handling â€” verify libraries/formats before claiming support.
4. Save/load STAGEnasty scene profiles; deterministic export.

### Phase 2 â€” MO2 bridge (requires design + user environment validation)
1. Registered executable / VFS-aware asset access.
2. Read `modlist.txt`/`plugins.txt` from active profile (with user-selected/profile detection rules).
3. Asset prioritization matching game load order.

### Phase 3 â€” In-game injection (new work; **KC go-ahead required**)
1. Dedicated void/studio cell strategy (own ESL/ESP resource or existing safe target â€” verify).
2. CLI/MO2 launch arguments, F4SE/console/batch injection path; **no automated game launch in this pass**.
3. UI hide/camera/pose/light application via script/extender hooks; validate OG/NG/AE.
4. Optional hot-reload (shared memory/WebSocket/local file protocol) â€” security/stability review first.

## Immediate next actions (proposed)
1. KC confirms checklist reorder (STAGEnasty front; exact position of Ambitious relative to CURATEnasy/MERGEnasty tail).
2. Create `D:\Claude\stageright\SCHEMA\scene-spec.v0.json` draft + examples mapping to Lightbox capture.
3. Inventory Lightbox 1.1.0 full structure (`server/`, `web/`, APIs, `anim.py` clips) to identify reusable composer primitives.
4. Write a short MO2 VFS feasibility note (what can be read when launched via MO2 vs standalone).
5. Only after KC go-ahead: prototype void-cell/injection research against a disposable profile.

## Risks / non-goals (current pass)
- No claim of HKX/FaceGen/full morph parity until implemented and verified.
- No claim of hot-reload or instant-engine injection working.
- No new framework masters/dependencies without KC OK.
- No game execution, no MO2 automation, no GUI control performed here.

