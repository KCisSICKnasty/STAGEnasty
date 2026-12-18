# STAGEnasty Set-Dressing Resources (workspace survey, 2026-11-09)

**Purpose:** identify resources that could be used to make set dressing/props for STAGEnasty compositions.  
**Hard rule:** *present in workspace or install* does **not** mean *cleared to include, redistribute, or ship*. Every mod/asset needs provenance and permission review before reuse/shipping. Prefer runtime access to the user's own vanilla/DLC/CC/mod install via VFS/MO2 when composing; do not bundle third-party assets without explicit clearance.

## 1. Primary source (preferred): user's own game install via VFS

STAGEnasty's best set-dressing source is the **user's own Fallout 4 Data/VFS view** (vanilla + DLC + CC + their enabled mods), because composition can reference assets at runtime without redistributing them.

Categories to index for set dressing (implementation target):
- **Statics/architecture:** walls, floors, rubble, ruins, roads, barricades, fences, doors, windows, signs.
- **Clutter/props:** junk, containers, crates, barrels, tires, furniture, posters/billboards/decals (as placed meshes/materials where applicable), terminals, vending, mannequins, lights/lamps.
- **Vehicles/wrecks:** cars, trucks, buses, boats, vertibirds, trains/subway pieces (where records/assets exist).
- **Nature:** trees, plants, rocks, bones/carcasses, water FX/decals (engine-dependent).
- **Settlement/workshop:** craftable set pieces, markers/helpers (careful: workshop markers are gameplay objects, not always visual props).

Implementation note: FO4 Lightbox 1.1.0 already has VFS/archive/MO2-aware server patterns (`server/vfs.py`, `mo2.py`, `sources.py`, `esm_world.py`). STAGEnasty should build a read-only asset index over those patterns with provenance metadata.

## 2. Workspace-present candidates (local `F:\Claude\Sources\Imported Donor Mods`)

These folders are **present locally** and may be useful as *reference/inspiration/index targets* when a user has them installed and permissions allow. They are **not** automatically approved for STAGEnasty to ship/include.

### Visual set-dressing/texture/prop packs (high relevance)
- **ZP packs (multiple):** `ZP's Billboards Signs Posters*`, `ZPs Buildings*`, `ZPs Barrels*`, `ZPs Boats*`, `ZPs Buses*`, `ZPs Decals*`, `ZPs Gravestones*`, `ZPs Human Bones And Skeletons*`, `ZPs Landscape Noise Textures*`, `ZPs Lootable Containers*`, `ZPs Mannequins*`/`ZPs Unsettling Mannequins*`, `ZPs Mixed Vehicle Pack*`, `ZPs Paintings Pictures Frames*`, `ZPs Pebbles And Rubble Overhaul*`, `ZPs Plane Stingray Prydwen*`/`ZPs The Prydwen 2*`, `ZPs Post War Cars*`/`ZPs Tractor Train Motorcycle*`/`ZPs Trucks*`/`ZPs Tires*`/`ZPs Vertibird*`, `ZPs Submarines*`, `ZPs Terminals AIO*`, `ZPs Vaults*`/`ZP's Vault Crates*`/`Vending Machines*`/`Benches*`, `ZPs Turrets and Spotlights*`, `ZP's Shacks*`, `ZP's Gritty Interiors*`, `ZPs High Tech Interiors*`, `ZPs Gobos*`, `ZPs Fog Mist Dust Steam*`/`Puddles*`/`Virtual World*`/sounds/ambience packs (FX/audio relevance varies).
  - **Permission caution:** workspace notes mention ZP blanket texture grant in specific contexts and ZP CC inclusion approvals in CCCCC context; **do not generalize**. Each specific mod/pack's Nexus permission box, license, and KC's documented grants must be checked before STAGEnasy ships or repackages assets.
- **Posters/decals/graffiti:** `Proper Flyers and Posters*`, `Peeling Posters*`, `Graffiti Framework*`, `Reverse the Curse Sign*`, `Diamond City Billboards*`.
  - **Known workspace note:** `Graffiti Framework` (LeahTheUnknown) has blanket grant context in `Working Notes/Reusable Assets`/`Resource Catalog`/LINKS notes for set dressing in Vile/FYI (credit requested, no money charged) — **verify current permission record before use in a shipped artifact**.
- **Settlement/placement helpers & world pieces:** `Underwater Station Settlement*`, `Buildable Lighthouse*`, `Settlement Ambush Kit*` fixes, `Placeable FX - Waterfalls Fire Fog and More` (logged in LINKS as Zorkaz open permissions context; verify file/permission before use), workshop/lighting fixes, door/light/mesh fix mods.
  - **Use caution:** many are bugfixes/ESL patches/workshop records; useful as compatibility references, not generic set-dressing asset packs.

### What to *not* treat as set-dressing inventory by default
- Armor/weapon/clothing/body replacers (unless a specific prop version exists).
- Gameplay frameworks, scripts, patches, quest mods, NPC overhauls.
- Lighting/fix mods that alter behavior/records but don't provide reusable prop meshes for composition.

## 3. Existing workspace notes relevant to set dressing

- `Working Notes/LeahTheUnknown review/NOTES.md`: suggests Graffiti Framework/Glow Graffiti/Memorials/Paint the Town/Teddy Bears/Blood and Fire decor/Commonwealth Trash Collection/Realistic Cigarettes as ambient world flavour for FYI/Vile — **ideas, not clearance**.
- `Working Notes/Reusable Assets/DEEP-SCAN-2026-10-24.md`: Graffiti/URC/Gizmos/Salvage Tools with LeahTheUnknown blanket grant context (verify). Graffiti for Vile/FYI set dressing; URC/Gizmos have other uses.
- `Working Notes/Resource Catalog/LINKS.md`: Placeable FX 60974 logged for Deep End set dressing (El Ha/Zorkaz open-permissions context noted) — verify before use.
- `HANDOFF-CLAUDE-TO-CODEX-2026-10-24.md`: Lighthouse 34081 mesh used as Sables set dressing context (KC decision noted); Mutant Menagerie marine assets limited by permission/CC-BY constraints as recorded — do not generalize.

## 4. STAGEnasty implementation plan for set dressing

1. **Phase 0 (safe):** define `prop` scene entities (done in schema draft) and a read-only asset browser/index over VFS categories (STAT/SCOL/MSTT/FURN/static NIF paths, loose/BA2 meshes/materials/textures). No redistribution.
2. **Curation model:** tag assets with `sourceKind` (vanilla/DLC/CC/mod/generated), `plugin`, `archive/modName`, `path`, and `permissionState`. Default mod assets to `unreviewed`.
3. **Composer UX:** searchable categories (Architecture, Clutter, Furniture, Signs/Decals, Vehicles, Nature, Lights, FX markers), thumbnails/previews via Lightbox render path where feasible, drag/place with transform gizmo.
4. **Original/generate-first for shipped packs:** if STAGEnasty ever ships a "studio prop kit", prefer original assets or assets with explicit redistribution clearance recorded in repo. Do not auto-harvest Imported Donor Mods.
5. **Clearance workflow:** before including any mod resource in a STAGEnasy deliverable, record Nexus mod page ID, author, exact files used, permission box/license/PM evidence, and credit text.

## 5. Recommended next search (permission-aware)

- Build a local manifest from `F:\Claude\Resource Library/catalog.json` / relevant catalogs filtered to `prop|static|clutter|furniture|settlement|workshop|billboard|sign|poster|container|vehicle|plant|decal` (read-only).
- Cross-reference with `Working Notes/Resource Catalog/LINKS.md` and permission JSONs under `D:\Claude\permissions` (if present) / `Working Notes` permission records.
- Produce a `stageright/docs/setdressing-catalog.workspace.json` with `path, source, categoryGuess, permissionSignal, reviewRequired=true` — **catalog only, no asset copying**.
