# Lightbox 1.1.0 Capture Contract (observed, for STAGEnasty export)

**Source basis:** `tools/capture.py` and `web/js/main.js` `runCapture`/init capture handling in FO4 Lightbox 1.1.0 (`F:\Claude\Sources\FO4 Lightbox 1.1.0...`). Observed behavior, not a formal upstream spec.

## Entry points

1. **CLI:** `python tools/capture.py --out <dir> [--nif ...|--file ...|--armor ...] [options]`
2. **Web/headless:** server started locally; browser opens `/?capture=<base64url(JSON spec)>`; page waits until `<name>_manifest.json` exists in save dir.

## Capture spec fields (CLI → spec / web spec)

| Field | Type | Default/notes |
|---|---|---|
| `name` | string | derived from first nif/file/armor or `capture` |
| `nifs` | string[] | Data/VFS mesh paths (`--nif`, repeatable) |
| `files` | string[] | absolute local `.nif` paths (`--file`, repeatable); loaded via `/api/nif?file=` |
| `armor` | object? | `{ id, variant:"default", sex, ground:false }` from ARMO record resolution |
| `ref` | `"m"\|"f"\|"none"` | reference body; `none` disables ref-body context |
| `outfit` | string | `vault\|leathers\|radstag` (CLI `--outfit` / `--suit` → `vault`) |
| `pose` | string | `auto` (relaxed idle by sex/ref context), `bind`, or clip id; capture init may preload relaxed idle before `runCapture` |
| `worn` | boolean | `false` = standalone/main role; `true` = worn on ref when applicable |
| `lighting` | array | presets like `noon,morning,evening,night,overcast,rain,foggy,glowingsea,radstorm,studio` or objects/parsed `WEATHER@HOUR` |
| `cameras` | string[] | observed presets: `front,back,left,right,three,threefront,top,below,belowfront` |
| `frame` | `"item"\|"body"` | camera framing target |
| `size` | `[W,H]` | e.g. `[1600,1200]` |
| `ss` | number | supersampling factor |
| `fov` | number | game/horizontal-ish FOV value used by UI (`#fov`) |
| `sheet` | boolean | contact sheet when multiple shots |
| `cloth` | boolean? | `runCapture` settles cloth by default (`spec.cloth !== false` → `R.settleCloth(3)`) |

## Observed `runCapture` behavior (important for exporters)

- Waits for weather presets.
- Sets ref/outfit if `ref` is not `none`.
- Role: `ref` when worn on a ref body, else `main`.
- Loads `nifs`, then `files`; if a loaded file has `attach_bone`, ensures skeleton.
- Loads `armor` (selects item, resolves variant/index/armature/swaps, records manifest item info), then loads ground or worn model.
- Settles cloth unless disabled.
- Iterates each lighting × camera: `setLighting`, `aimCamera(cam, frame, W,H)`, `settleTextures`, render/save shot, collect stats.
- Writes manifest: `name,spec,shots,warnings,started,finished,gpu,item?,models,sheet?,error?`.

## STAGEnasty exporter rules (v0)

**Can map (single-subject captures):**
- One actor/reference body + outfit preset + pose clip id/preset.
- One primary equipped/worn mesh file or Data NIF path, or one ARMO record/variant/sex/ground.
- Viewport-like camera preset (`lightboxPreset`) → Lightbox camera name.
- Simple lighting preset (`environment.lightboxLighting` / light hint) → Lightbox lighting.
- `renderTarget` width/height/ss/frame/fov.

**Cannot map directly (warn/fail depending on strictness):**
- Multiple actors/props placed in one composed studio scene.
- Authored custom lights (omni/spot positions, 3-point rigs) — Lightbox uses lighting presets/weather, not arbitrary placed lights.
- Arbitrary authored camera transforms/DOF/focal distance — Lightbox uses named camera presets + framing/FOV.
- Bone overrides, morph sliders, HKX splice timelines.
- Game-void-cell injection payloads (future; requires KC go-ahead).

## Manifest expectations
CLI waits for `<name>_manifest.json` and reads `shots`, `gpu`, `item`, `models`, `sheet`, `warnings`, `error`. STAGEnasy tools consuming Lightbox output should treat missing manifest as timeout/failure.
