---
name: medical-3d-animation
description: Create or revise code-rendered 3D medical teaching animations with clear anatomy, procedural steps, Chinese labels and MP4 delivery. Use for requests to animate anatomy, disease mechanisms or operations, especially when precise geometry and editability matter.
---

# Medical 3D animation

Create an editable 3D scene and a reviewable MP4. Use the user's clinical brief to identify the anatomy, viewing plane, spatial relationships, instruments, and timeline. For unfamiliar anatomy or treatment decisions, check reliable clinical sources before modeling. Distinguish confirmed anatomy from illustrative motion and use clear labels for key structures. Avoid depicting a patient when the brief calls for a clean teaching schematic.

For this user's cesarean-scar-defect project, the reusable code example is at `assets/cesarean-scar-defect/source`. The source example is included for adaptation. Its rendered videos are kept in the original project and are not bundled with this skill. Inspect only the modules relevant to the new task. The existing model represents a mid-sagittal uterus, anterior lower-segment niche, cervix and anterior bladder. `film.py` drives the 40-second repair sequence. `explain.py` drives the 18-second disease explanation. These files are examples to adapt, not generic anatomy templates.

## Workflow

1. Turn the brief into timed shots. Confirm the position, depth and motion of every clinically important structure. Check that labels accurately name what is visible.
2. Build geometry and animation in code so camera, colors, timing and labels remain editable. Use Python, ModernGL and shaders when this project is a suitable starting point. Choose another renderer when the requested anatomy or interaction benefits from it.
3. Render low-resolution stills at the beginning, critical transition frames and ending. Inspect for incorrect spatial relationships, mislabeled features, clipping, illegible text and abrupt motion. Correct the scene before a full render.
4. Export a high-quality MP4, then verify its duration, frame rate, dimensions and decode integrity. Review representative frames from the encoded video. Keep the source and final media together when the user wants reuse.
5. If placing video in a presentation, use an embedded player or a working internal slide link and test playback and return navigation in the intended viewer.

Treat generated models as teaching illustrations. If a frame suggests a diagnostic measurement, show clearly which endpoints are measured. For surgical scenes, check each action and instrument against the requested procedure. Do not infer a universal operative indication from a label or classification alone.
