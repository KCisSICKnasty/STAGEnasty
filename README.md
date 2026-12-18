# STAGEnasty

**STAGEnasty** is a standalone Fallout 4 screenshot studio for KC's mods. Its normal workflow is to load assets from the installed game and selected mod profile, compose a scene, and render screenshots externally without launching Fallout 4. FO4 Lightbox is a feature and workflow reference. STAGEnasty uses its own renderer and runs without Lightbox installed. The earlier engine-injection proposal is historical and outside the standalone screenshot scope.

Working folder: `D:\Claude\stagenasty`. The launcher reads the adjacent Python tools on every run.

## Build a scene from MO2

Run `py Studio.pyw` from this folder with Python 3.12+ and Tk. The picker defaults to the portable Suite and Default profile. Choose a different MO2 folder or profile before adding meshes. Switching profiles clears the scene list.

1. Search enabled mods by name. Select one to read its loose meshes and active Main BA2 directory.
2. Double-click meshes in the order you want them arranged. Remove a selection to drop it from the scene.
3. Choose **Save scene and render** and give it an unused name outside the instance. The picker writes a Blender scene, PNG and diagnostic log. The PNG opens after rendering.
4. For multiple objects, open the saved scene in Blender and select each mesh group's parent empty in the Outliner. Move, rotate or scale it with G, R or S. Check the camera framing, save, then use the existing render command with a fresh PNG filename.

Command-line example from a writable capture folder:

```powershell
D:\Claude\stagenasty\STAGEnasty.exe profile meshes/reappliances/pressure_washer_compressor.nif pair.blend pair.png --mod "Reappliances - The Abraxo Pressure Washer" --add meshes/reappliances/pressure_washer_collector.nif
```

Repeat `--mod` to include additional asset providers and `--add` for additional objects. Override the defaults with `--instance` and `--profile`. Only selected enabled mod folders participate. Loose files take priority in modlist order. Matching Main and Textures BA2s use active plugins.txt order, with later plugins winning. Identical virtual paths share one winner. This does not mount MO2's virtual filesystem, overwrite, game Data, INI archives or redirected directory settings. Large mods can take time to list.

**Status (2026-11-09)** — First standalone capture build verified on the Pressure Washer mesh. It imports one loose NIF, resolves diffuse textures under a loose asset root, saves a Blender scene, and renders a PNG. A fresh-process recapture matched the first image pixel for pixel.

## Capture from Windows

Run the launcher from a terminal with its adjacent `tools` directory.

```powershell
.\STAGEnasty.exe new "D:\path\weapon.nif" "D:\path\mod-assets" "D:\captures\weapon.blend" "D:\captures\weapon.png"
.\STAGEnasty.exe render "D:\captures\weapon.blend" "D:\captures\weapon-repeat.png"
```

The asset root contains `materials` and `textures` directories. Use existing output directories and unused filenames. Default local dependencies are Blender at `D:\Blender\blender.exe`, PyNifly 30.1.0 in the F-drive Sources library, and texconv in Modders Resources. Override them with `STAGENASTY_BLENDER`, `STAGENASTY_PYNIFLY`, and `STAGENASTY_TEXCONV` when needed. Recapture reopens the saved scene with packed diffuse textures and uses Blender.

This build uses Workbench lighting and static bind geometry. Importer warnings for environment maps, wet material templates, and lag-bone controllers surfaced during the weapon test. Interactive composition, archive/profile browsing, and animation remain future milestones.

## Capture directly from BA2s

```powershell
.\STAGEnasty.exe archive "meshes\path\weapon.nif" "D:\captures\weapon.blend" "D:\captures\weapon.png" --ba2 "D:\mods\Example - Main.ba2" --ba2 "D:\mods\Example - Textures.ba2"
```

The archive mode takes explicit Main and Textures BA2 paths and reads their requested members into temporary storage. Paths inside the archives are case-insensitive. Later `--ba2` inputs win when both contain a member. An optional `--loose` asset root takes priority over the supplied archives. This is an explicit source order. MO2 profile discovery is a separate milestone.

DX10 texture reconstruction uses the local MERGEnasty Python source tree at `D:\Claude\MERGEnasty\src`. Set `STAGENASTY_MERGENASTY` to override that path. The launcher package contains STAGEnasty code and icon assets. The local Blender, PyNifly, texconv, and MERGEnasty tools are used from their installed paths.

## Archive capture check (2026-12-12)

Archive mode stages the selected NIF, its named materials and their referenced textures together before PyNifly imports geometry. Use `STAGENASTY_TEXCONV` for a custom converter. Automatic lookup checks the Suite toolchain's May 2026 texconv, then VRAMr and FO4Edit. Blender's factory texture search directory is cleared only inside the background capture process.

To check parity, extract the same Main and Textures pair to a clean loose root. Capture the same NIF using `new` and `archive`, then run `render` on the archived scene. Compare decoded RGB pixels because PNG metadata varies. The Abraxo compressor in `Pressure Washer\fix-2026-12-01\pkg\Data` matched on all three paths with 12 meshes and 12 diffuse bindings. PyNifly still warned about a missing shared cubemap, a wet template and unsupported lag-bone controllers. This check covers static Workbench output only.

## Start here
- `docs/STANDALONE-SCREENSHOT-SCOPE.md` — current game-free screenshot direction and build options.
- `assets/STAGEnasty.ico` — Windows launcher icon. `assets/STAGEnasty.png` is the transparent source.
- `STAGENASTY-DESIGN-FOUNDATION.md` — current focus pass, constraints, phased roadmap.
- `design/intake-2026-10-28/user-brief.txt` — retained design brief (technical claims unverified).
- `design/intake-2026-10-28/intake.json` — intake metadata.
- `design/intake-2026-10-28/STAGENASTY-NAME-NOTE.md` — name authority note.
- `SCHEMA/stagenasty-scene-v0.schema.json` — draft composition schema (v0).
- `SCHEMA/stagenasty-scene-v0.example.json` — example scene mapping toward FO4 Lightbox capture concepts.
- `SCHEMA/fixtures/unsupported-multi-actor.v0.json` — exporter warning/limits fixture.
- `docs/LIGHTBOX-REUSE-MAP.md` — FO4 Lightbox 1.1.0 reuse analysis.
- `docs/LIGHTBOX-DEEP-READ.md` — main.js/gizmo.js/anim.js authoring primitive inventory.
- `docs/LIGHTBOX-CAPTURE-CONTRACT.md` — observed capture spec/manifest contract.
- `docs/SETDRESSING-RESOURCES.md` — workspace set-dressing resource survey (permission-aware).
- `tools/export_lightbox_capture.py` — historical comparison exporter outside the STAGEnasty app and capture path.

## Workspace context
- Intake/judgment: `D:\Claude\Working Notes\Suite Expansion\STAGENASTY-INTAKE-2026-10-31.md`
- Upstream reference: `F:\Claude\Sources\FO4 Lightbox 1.1.0 109801 1.1.0 2026-10-11T06-16Z gXceq1dR4\FO4 Lightbox` (read-only reference; do not modify upstream in place).
- Local patched Lightbox copy precedent: `D:\Claude\appliance weapons\build\pressure-washer\lightbox-local\LOCAL-PATCH.md` (pressure-washer-only changes; re-copy upstream before other uses).

## Constraints
- No game launches or GUI control without KC asking.
- IAF / Workshop Framework / HUDFramework integrations optional only; adding requirements needs KC OK.
- Prefer own handlers over new masters/dependencies.
- Target OG/NG/AE where feasible; do not promise absolute compatibility.
- Track asset provenance and permissions for every parsed/reused asset.

## KC direction (2026-11-09)
- STAGEnasty moved to the front; focus work on STAGEnasty.
- Ambitious saved for last (tail-order details pending KC confirmation before checklist files are saved).

## Repository, CI & License

- See [ECOSYSTEM.md](ECOSYSTEM.md) for cross-links to related `KCisSICKnasty` repositories and customized forks.
- Automated Python/JSON syntax checks run via `.github/workflows/ci.yml`.
- Built executables (`STAGEnasty.exe`), `build/`, and `dist/` outputs are excluded via `.gitignore`.
- Licensed under the [MIT License](LICENSE).
