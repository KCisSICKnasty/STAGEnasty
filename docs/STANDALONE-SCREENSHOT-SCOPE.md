# STAGEnasty standalone screenshot scope

KC wants a studio for screenshots of any Suite mod without launching Fallout 4. The full authoring and capture loop runs externally. The launcher should use the supplied eye art. An EXE can embed the ICO. A batch launcher can use the ICO through a Windows shortcut.

## What should improve on Lightbox

- Browse assets by mod and resolve loose files, plugins, BA2s, and the selected MO2 profile read-only.
- Compose multiple actors and props in a reusable scene with transforms, equipment, pose, camera, and lighting controls.
- Export clean PNG screenshots and repeatable camera presets, with missing assets and unsupported rendering features visible before capture.
- Test a weapon, an equipped character, and a multi-object scene against the installed assets. Include the Pressure Washer weapon-skin collapse as a renderer regression case.

## Independent implementation

KC confirmed that STAGEnasty must run without Lightbox installed. Lightbox is a reference for workflow, feature coverage, and comparison screenshots. The app uses independently authored code and does not ship, import, invoke, or depend on Lightbox. The existing scene-to-Lightbox exporter is a historical comparison utility outside the app and capture path.

The first runnable milestone is a native Windows launcher using the supplied icon and an external viewer that can open a real Fallout 4 mod mesh with its materials and textures, frame it, save the scene, and repeat the capture to PNG. Prove that milestone with Lightbox absent and Fallout 4 closed.

Extend the asset resolver from local loose files to BA2s and then the selected MO2 profile. Add persistent transforms, multiple objects, equipped characters and posing in that order. Keep asset provenance and render warnings in each capture. Validate mesh/material fidelity, missing assets, and weapon-rooted skinning independently. Full game rendering parity remains a separate verification target.

## Launcher icon

Source: KC-supplied sub badge 6.png. Removed 16,930 border-connected pure-white pixels; the other 68,330 RGBA pixels are byte-identical after decoding. Original interior whites remain opaque. The ICO contains seven sizes from 16 to 256 pixels.
