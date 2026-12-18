# Standalone capture implementation plan

> **For agentic workers:** Use superpowers:executing-plans to implement this milestone.

**Goal** — Open a real Fallout 4 mod mesh with diffuse textures, save the scene, and repeat the PNG capture with Fallout 4 closed.

**Architecture** — An icon-bearing Windows CLI calls Blender in background mode. PyNifly imports NIF geometry and reads BGSM/BGEM data. The initial loose-file resolver reports missing material inputs. The saved Blender scene packs its textures so recapture can reopen it directly.

- [x] Implement open and recapture in `tools/capture_mesh.py`.
- [x] Compile `launcher/Program.cs` with the STAGEnasty ICO.
- [x] Run the launcher against the Pressure Washer assets. Verify the render, the same-process-free recapture, and the missing-input failure.
- [x] Record artifacts and limits in the workspace handoff and libraries.
