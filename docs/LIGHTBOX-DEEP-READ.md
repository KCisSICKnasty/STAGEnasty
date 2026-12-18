# FO4 Lightbox 1.1.0 — Deep Read (composer-relevant primitives)

**Scope:** `web/js/main.js` (150,973 bytes), `web/js/gizmo.js` (13,057), `web/js/anim.js` (4,163), plus supporting observations from `web/index.html`, `server/app.py` (partial), `server/anim.py`, `server/mo2.py`, `tools/capture.py`. Read-only analysis of upstream source at `F:\Claude\Sources\FO4 Lightbox 1.1.0 109801 1.1.0 2026-10-11T06-16Z gXceq1dR4\FO4 Lightbox`. This is an implementation inventory, not permission to redistribute code.

**Goal:** identify primitives a STAGEnasty external studio composer can reuse, wrap, or must replace.

---

## 1. High-level architecture

Lightbox is a **local viewer/capture tool**: Python server reads the user's FO4 install (and MO2 profile context) without writing to it; browser WebGL UI renders NIF scenes, applies HKX/NIF animation, and can run headless capture via `/?capture=<base64url JSON>`.

Key layers:
- **Server** (`server/*`): VFS/archive access, MO2/profile resolution, NIF/material/HKX parsing, scene building, armor record resolution, weather/world data, HTTP API.
- **Web UI** (`web/index.html`, `web/js/*`): sidebar controls (Scene/World/Ref/Environment/Animation/Camera), renderer, gizmo overlay, animation playback, particles/cloth/weather/world.
- **CLI capture** (`tools/capture.py`): starts server, drives headless browser, saves PNGs/manifest.

It is **not** a full multi-object authoring studio with persistent scene files, drag-drop asset placement from a mod-indexed library, custom placed lights/cameras as first-class editable scene objects, morph/bone rigging UI, or in-game injection.

---

## 2. UI surface (from `index.html` ids/sections)

Observed sections:
- **Scene:** mesh search (`#search`/`#results`), model list (`#models`), clear all.
- **World:** cell search/layer/radius, backdrop toggles (black/grey/grid/even light), place buttons, "Play as character" (game mode `G`).
- **Ref:** male/female body buttons, outfit toggles (`vault`, `leathers`, `radstag`), body-mod handling, file picker to wear a `.nif` on ref body.
- **Environment:** weather slider/value, game hour, time playback/rate, sun azimuth, shadows/floor toggles.
- **Animation:** body pose slider (`bind`/relaxed idle/walk/jog/run/sprint via pose system), HKX clip search/results, play/pause/restart/speed, sequence select, cloth simulation controls.
- **Camera/quality:** FOV, exposure mode (auto/manual), EV, bloom/imagespace grade/LUT/SSAA/SAO/decals/particles.

Composer implication: Lightbox already has useful **inspection/control panels** but they are organized around viewing a current model/ref/cell, not composing and saving an authored scene.

---

## 3. Scene/model primitives (`main.js` + renderer API usage)

### 3.1 Model lifecycle
`main.js` uses renderer methods (observed):
- `R.addModel(scene, { role })` — adds a built scene/model; roles seen include `main`, `ref`, `cell`, template/cell usage.
- `R.removeModel(model)` — removes model; selection/ref/item lists are kept in sync manually.
- `R.models` — current model collection.
- `R.setModelXform(model, xfOrNull)` — applies local/view transform; `null` resets (used by gizmo reset/delete-selection handling).
- `R.pick(x, y)` — screen-space picking for selection.
- `R.selection` — current selection (`kind: 'model'|'shape'|'cell'` patterns observed).
- `R.scheduleSweep()` — cleanup/update after removals.

State in `main.js` tracks `refModels`, `refSex`, `refOutfit`, `itemModels`, `item/itemVariant`, etc. **There is no first-class multi-actor scene graph with named actors/props persisted to disk**; state is page runtime plus settings/snapshot behavior.

### 3.2 Reference body / outfit system
Functions/patterns observed (`~1081+`, `1102+`):
- `setRef(sex, outfit='')` / `setReference()` manage body selection and outfit dressing.
- Outfits: `vault`, `leathers`, `radstag` (and button wiring); outfits dress the chosen body, not standalone.
- Outfit presets map to server `REFERENCES` entries (`app.py` shows `vault_m/f`, `leathers_m/f`, `radstag_m/f`, body/head/hands/eyes composition).
- Body-mod awareness exists (`body_mods`, `showBodyMods`).

Composer reuse: this is a strong primitive for **"reference actor + outfit preset"**. STAGEnasty can generalize it into `actor.referenceBody/outfitPreset/bodyAssetIds/outfitAssetIds`.

### 3.3 Armor/variant resolution
Observed `~944-1078`:
- Item search: `/api/armors?q=...`; select by formid via `/api/armor?id=...`.
- `resolveItem()` chooses armature/addon index (prefers human race addon), applies OMOD variant swaps/removals.
- Can wear male/female worn model on ref body or load ground model.
- Material swaps and model provenance (loose/archive/mod, badges) are surfaced.
- Race conditions handled via `itemSeq`/`itemLatest` so newest Wear/Ground wins.

Composer reuse: excellent basis for **plugin-record-driven equipment** (`ARMO`/variant/sex/ground) in STAGEnasty asset references. Exporters may target Lightbox `--armor/--variant/--sex/--ground` where the scene is a single-item capture.

---

## 4. Transform gizmo (`web/js/gizmo.js`)

`Gizmo` is a **2D canvas overlay** over the view; it changes only Lightbox display state (`renderer.setModelXform`), never NIF files.

Behavior:
- Targets: selected model; if a selected model is part of the reference body (`refBody`), targets the whole reference body group.
- Pivot: middle of targets' bounds, adjusted by existing transform (`xf.c + xf.t` or bbox center).
- Handles: three axis arrows (move), three rings (turn), three axis cubes (scale axis), center cube (uniform scale). Colors X red/Y green/Z blue.
- Interaction: `hit(x,y)`, `begin/move/end`; drag computes axis param / ring angle in character-space axes; `Ctrl` snaps (1 unit, 15 degrees, 5%).
- Transform model: `xf = { t:[x,y,z], r:<3x3 column-major>, s:[x,y,z], c:<pivot> }`.
- HUD summary via `summary()` shows moved/turned/scale deltas.
- Performance: redraws only when picture changes (`_key` cache); enabled flag disables (e.g. game mode).

Composer implications:
- **Reusable concept:** per-selection transform gizmo, group transform for linked body parts, non-destructive display transforms.
- **Limitations for STAGEnasty:** only selected model or whole ref body; no multi-select, no scene hierarchy editor, no snap-to-surface/sub-mesh attachment authoring, no persistent scene serialization from gizmo state except whatever app state captures.

---

## 5. Animation and pose primitives

### 5.1 NIF controller sampling (`web/js/anim.js`)
Pure playback helpers:
- `scaledTime(c,t)` — NiTimeController loop/reverse/clamp semantics.
- `sampleKeys` — constant/linear/quadratic Hermite/TBC interpolation.
- `sampleTransform` / `transformMatrix` — applies rotation (quat or XYZ keys), translation, scale to base node matrix; respects invalid sentinels.

Used for NIF-embedded controller playback in the renderer/scene.

### 5.2 HKX clip system (`server/anim.py`, `main.js`)
Server:
- Parses skeleton HKX (`SKELETON_HKX`) and clip HKX via `vendor/anim_fo4.py`.
- Named `CLIPS` for judging worn items (male/female relaxed idle, walk/jog/run/sprint, jump variants; `in_place` for locomotion clips to drop root XY travel).
- Returns decomposed per-track transforms (`t/r/s` base64 float arrays), duration/frames, annotations, `root_speed`, `additive` flag.

Client (`main.js` ~1548-1636+):
- `ensureSkeleton()` loads vanilla skeleton once.
- `playClip(path,inPlace,label,quiet)` caches loading, avoids redundant requests, handles superseded loads (`clipSeq/clipLatest/clipLoading/clipShown`), calls `R.setClip(clip)`.
- `playPose(id,quiet)` maps pose slider ids to clips (`idle` follows ref sex; walk/jog/run/sprint/jump categories implied by clip system). Treadmill speed helper maps clip names to movement speed for cloth behavior.
- HKX search UI finds clips; creature/Power Armor/1st-person skeleton mismatches may be dimmed (observed comment).

Composer implications:
- **Reusable:** clip catalog concept, in-place locomotion handling, skeleton-bound clip application, pose presets.
- **Gaps:** no HKX splicing/timeline editor, no bone-by-bone rigging sliders, no morph/FaceGen expression editor in these files. STAGEnasty Phase 1/2 must add those carefully.

---

## 6. Camera, environment, and capture flow

### 6.1 Camera
Renderer has `camera` state (`target,yaw,pitch,dist,pan`), `cameraMatrices`, WASD fly controls, `fov` setting, quality/dynamic resolution behavior. UI exposes FOV and exposure/bloom/imagespace/SSAA/SAO/decals/particles toggles. "Play as character" game mode is separate from studio authoring.

Composer implication: viewer camera is useful for preview; STAGEnasty needs **authored camera objects** (multiple named cameras, focal/DOF intent, export targets), not just the current viewport camera.

### 6.2 Environment / world
Weather presets and game hour are first-class in UI; `pickBackdrop` supports black/grey/grid-style backdrops (NifSkope/Outfit Studio-like) and places/cells. `app.py` tracks weather/world state and MO2/profile-aware data loading.

Composer implication: can map STAGEnasy `environment.lightboxLighting` to Lightbox presets/`WEATHER@HOUR`; custom placed lights from the brief require new renderer/scene support.

### 6.3 Capture spec contract (`main.js` `runCapture`, ~1942+)
`runCapture(spec)` (triggered by `?capture=<base64url JSON>`):
1. Enables capture UI mode; collects warnings.
2. Waits for presets.
3. Applies `ref`/outfit if requested.
4. Loads `nifs` (Data paths) with chosen role (`ref` if worn on body, else `main`) and `files` (disk NIFs via `/api/nif?file=...`; ensures skeleton when `attach_bone`).
5. Optional `armor` record: resolves variant, loads ground or worn item on specified sex/ref.
6. Settles cloth (`settleCloth(3)`) unless disabled.
7. Sets FOV, iterates `lighting` x `cameras`, aims camera (`aimCamera`), settles textures, renders/saves PNGs, builds contact sheet, writes manifest JSON.

Manifest includes spec, shots (lighting/camera/stats), GPU, warnings, item/model info, errors.

CLI side (`tools/capture.py`): constructs spec with `name, ref, outfit/suit, pose, worn, nifs, files, lighting, cameras, frame, size, ss, fov, sheet`, optional `armor {id,variant,sex,ground}`; encodes base64url to `?capture=`.

**STAGEnasty exporter mapping target:** v0 `exports.lightboxCapture.conceptualMapping` should become a validated, exact mapping:
- single-ref/armor capture: map actor ref/outfit/pose, armor record or file/NIF, camera preset, lighting preset, size/ss/fov/frame.
- multi-actor/custom-light scenes: **no direct Lightbox equivalent**; require either multiple captures/compositing strategy (limited) or Phase 3 in-game capture path.

---

## 7. MO2 / VFS / data-source primitives (server)

Observed:
- `server/mo2.py`: reads `ModOrganizer.ini`, resolves game/mods/profiles/overwrite dirs, parses QSettings-style INI values, understands profile `modlist.txt`/`plugins.txt` semantics (from module docstring/early code), hides `.mohidden`, indexes relevant data subfolders (`meshes,textures,materials,strings`).
- `server/vfs.py`/`sources.py`/`app.py`: `State.vfs`, archive views, stamps/dependency tracking, source status reporting (`game` vs MO2 profile in `main.js` init).
- `main.js` can load `.nif` files worn on ref body from disk (`#refFileInput`, `/api/nif?file=` capture path).

Composer implication: STAGEnasy asset indexing can borrow MO2/profile discovery patterns, but must define behavior for **standalone mode** vs **launched through MO2** (VFS hook) and preserve provenance (`plugin/archive/modName/path/permissionState`).

---

## 8. Gaps to fill for STAGEnasty composer

| STAGEnasty need | Lightbox status | Action |
|---|---|---|
| Persistent authored scene files | No scene authoring format; snapshots/settings exist for app state | Use `SCHEMA/stagenasty-scene-v0.schema.json`; add versioned save/load. |
| Drag-drop asset library (BA2/mod-indexed) | Search/load by mesh path, file, armor record; not a full mod-named library UX | Build asset indexer over VFS/MO2/profile data; add provenance/permissions. |
| Multi-actor composition | One ref body group + item models + main/cell context; gizmo targets selection/ref group | Introduce actor/prop entities, hierarchy, multi-select. |
| Sub-mesh/attachment snapping | Attach-bone handling exists in some load paths; no general snap UI | Design attachment constraints on skeleton sockets/bones. |
| HKX splicing, bone/finger rigging, morph sliders | HKX clip playback and pose presets; NIF controller sampling | Phase 1+ research/implementation; verify formats before claims. |
| Custom omni/spot lights + 3-point templates | Weather/time/EV/backdrops; not authored light objects | Add light entities and renderer support (or export-time approximation). |
| Authored camera rig / DOF preview | Viewport camera + FOV; capture has camera presets | Add camera entities, DOF controls, active-camera selection. |
| One-click game boot/injection, hot-reload | **No** (viewer/capture only) | Phase 3, KC go-ahead required; void cell/F4SE/console/MO2 CLI/listener design. |
| Non-destructive export provenance | Manifests capture useful metadata | Carry provenance/credits/permission state into every export artifact. |

---

## 9. Practical next step (Phase 0)

1. Implement a **pure-Python** `stageright/tools/export_lightbox_capture.py` that accepts a v0 scene (or a constrained single-actor subset) and emits:
   - a Lightbox capture JSON spec compatible with `tools/capture.py`/`?capture=`, or
   - a `capture.py` command line,
   with explicit warnings for unsupported fields (multi-actor, custom lights, authored cameras/DOF, morph overrides).
2. Define fixture scenes under `SCHEMA/fixtures/` for: ref+outfit+pose, armor variant worn, local file NIF, unsupported-multi-actor rejection.
3. Read `app.py` capture endpoint and `main.js` capture parsing fully to lock the exact spec field names accepted by Lightbox 1.1.0.

*This deep read supports STAGEnasty planning; it does not implement the composer or game injection.*
