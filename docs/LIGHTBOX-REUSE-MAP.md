# FO4 Lightbox 1.1.0 — Reuse Map for STAGEnasty

**Reference source (read-only):** `F:\Claude\Sources\FO4 Lightbox 1.1.0 109801 1.1.0 2026-10-11T06-16Z gXceq1dR4\FO4 Lightbox`

This is a codebase capability map, not a permission grant and not a claim that STAGEnasty may ship Lightbox code unchanged. Check Lightbox license/permissions before reuse/distribution. STAGEnasty should prefer building its own handlers where practical and keep upstream unmodified except documented local patches (see `appliance weapons\build\pressure-washer\lightbox-local\LOCAL-PATCH.md`).

## What Lightbox 1.1.0 already provides

| Area | Files (observed) | Relevance to STAGEnasty |
|---|---|---|
| **Headless capture pipeline** | `tools/capture.py` | Strong starting point. Starts local server, launches headless Edge/Chrome, passes capture spec, waits for manifest, cleans up. Supports NIF/Data path, local file, ARMO+variant+sex/ground, ref body/outfit (`vault/leathers/radstag`), pose (`auto/bind/clip id`), lighting presets/`WEATHER@HOUR`, cameras, frame/size/ss/fov, manifest with GPU/models/swaps/warnings/luma metrics. |
| **Animation/HKX clips** | `server/anim.py`, `server/havok.py`, `server/vendor/anim_fo4.py` | Reads skeleton HKX/NIF and animation HKX from user install; exposes named `CLIPS` and arbitrary HKX path support in UI (capture CLI accepts CLIP ids). Useful reference for pose preview; full bone-rigging UI is beyond current capture CLI. |
| **MO2 awareness** | `server/mo2.py` | Reads MO2 instance/profile/modlist/plugins/ini context without running MO2. Directly relevant to STAGEnasty brief requirement for MO2 profile sync and VFS-aware asset visibility. |
| **Virtual file system / archives** | `server/vfs.py`, `server/sources.py` | Reads from user install/archives as configured. Reuse pattern for BA2/loose asset access; STAGEnasty may need a broader asset index and explicit MO2 VFS parity. |
| **Scene/model/material parsing** | `server/scene.py`, `server/fo4nif.py`, `server/materials.py` | NIF/material scene construction for viewer/capture. Useful for preview/export; STAGEnasty composer will need richer scene graph authoring. |
| **Weather/world context** | `server/esm_weather.py`, `server/esm_world.py`, `web/js/weather.js`, `web/js/world.js` | Environment presets and world/places features. Useful for environment selection; not the same as a drag-and-drop studio with custom placed lights/cameras. |
| **Web viewer UI** | `web/index.html`, `web/js/main.js`, `gizmo.js`, `anim.js`, `renderer.js`, `shaders.js`, etc. | Mature viewer/render stack. Could inform a composer UI, but STAGEnasty brief describes a desktop studio workflow (drag/drop, transform handles, libraries, MO2 integration, injection). Large `main.js` suggests careful extraction if reused. |
| **Server app** | `server/app.py` | Local HTTP API/server. Contains capture-related handling (`capture=` query observed). Good reference for request/response patterns and cache/stamp behavior. |
| **Cloth/particles/quality extras** | `server/cloth.py`, `web/js/cloth.js`, `particles.js`, `quality.js` | Nice-to-have; not core to STAGEnasty MVP. |

## Gaps STAGEnasty must add (not present as full product in Lightbox)

1. **Authoring scene graph:** multi-actor/multi-prop composition with persistent transforms, selection, undo/redo, save/load scene files.
2. **Transform gizmos as authoring tools:** Lightbox has `gizmo.js`; STAGEnasty needs scene-authoring semantics and exportable transforms.
3. **HKX splicing / bone rigging / morph sliders:** Lightbox previews clips; STAGEnasty brief wants manual joint/finger tuning and FaceGen morph/expression controls — format support and UI/workflow are nontrivial.
4. **Virtual lighting/camera rig authoring:** beyond preset weather/camera names; custom omni/spot placement, three-point templates, DOF preview tied to authored cameras.
5. **BA2/mod asset browser indexed for authoring:** searchable catalog with MO2 mod names, sub-mesh snapping to skeletons, armor/weapon mod attachment UX.
6. **Export to in-game injection:** dedicated void cell, console/F4SE/batch startup, UI hide, camera/actor/light spawn/pose — **new work**, requires KC go-ahead before game execution.
7. **Hot-reload/live sync:** shared memory/WebSocket/local protocol with in-game listener (`.pex` or equivalent) — **new work**, security/stability sensitive.

## Recommended reuse strategy

- **Do:** treat Lightbox 1.1.0 as the baseline for *external render/capture* and *install/MO2/HKX/NIF parsing references*. Define STAGEnasty scene spec v0 to export into Lightbox-compatible capture inputs where possible.
- **Do:** keep local patches minimal and documented (LOCAL-PATCH.md pattern). Re-copy upstream before unrelated use.
- **Do:** verify Lightbox license/redistribution terms before embedding code in STAGEnasty deliverables.
- **Don't:** claim the full STAGEnasty brief is already implemented because Lightbox exists.
- **Don't:** launch game/MO2 or control GUI as part of implementation without KC asking.

## Immediate technical follow-ups
1. Read `server/app.py` capture endpoint/spec parsing fully (beyond line 260) and `web/js/main.js` capture handling to define an exact Lightbox capture export contract.
2. Read `server/scene.py` and `server/mo2.py` (rest) for asset resolution and profile behavior.
3. Prototype `stagenasty-scene-v0` → Lightbox capture exporter as a pure-Python, no-game script under `D:\Claude\stageright\tools\` (draft/spec only until validated).
4. Define MO2 VFS parity requirements for STAGEnasty indexer (standalone read vs launched-through-MO2 behavior).
