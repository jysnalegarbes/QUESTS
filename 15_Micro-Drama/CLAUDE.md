# AI micro-drama series: editing

Claude edits Jayson's AI-generated scenes (cuts, grade, effects, captions) with free tools.
**Status 2026-12-05: Kdenlive UNINSTALLED at Jayson's request; he edits in CapCut.** The `.kdenlive` pipeline below is archived (it can't render without Kdenlive). Still useful: the series LUT (`luts/series-look-v1.cube`, load in CapCut via Adjust → LUT) and `tools/make_lut.py` to retune it.

## Folders
- `source/` original generated clips (gitignored; QUESTS is a PUBLIC repo: no media in git).
- `media/` prepared clips: 1080p lanczos upscale + light unsharp of each source, H.264 CRF 12
  (`ffmpeg -i source/X.mp4 -vf "scale=1920:1080:flags=lanczos,unsharp=5:5:0.35:5:5:0" -c:v libx264 -crf 12 -preset slow -c:a copy media/X_1080.mp4`).
- `luts/` series look. `tools/make_lut.py` builds `series-look-v1.cube` (pure Python; tune `LOOK`, re-run).
- `edits/<ep>.json` edit list (clips, trims, fades, look settings, audio gain) → `python -I tools/build_project.py edits/<ep>.json` → `projects/<ep>.kdenlive`.
- `renders/` final MP4s, `stills/` check frames (both gitignored).

## Render
`kdenlive.exe --render --no-welcome projects/<ep>.kdenlive renders/<out>.mp4` (Kdenlive's own loader: a project that renders here opens in the app). Default preset MP4-H264/AAC.

## Effect chain (sequence/master effects, apply to every clip)
LUT (avfilter.lut3d) → vignette (MLT `vignette`, radius 0.5 / smooth 0.6 / opacity 0.72 ≈ −10% edges) → grain (avfilter.noise, temporal, 12) → fade (keyframed `brightness`) → letterbox bars (2× avfilter.drawbox, 60 px = 2:1).

## Gotchas (learned 2026-12-05)
- Picture fades go on the master AFTER the look, never on clips: LUT lifts black + vignette shades it → visible oval during fades.
- avfilter.drawbox: `av.t` must be a number (bar height); `fill` is read as 0 → no bar.
- MLT `grain` brightens the image; use avfilter.noise. Grain below ~10 disappears in the H.264 render.
- Never write the audio-track helper filters (volume/panner/audiolevel with internal_added): Kdenlive adds its own, and hand-written ones crashed it ~12 s after opening.
- Kdenlive drops effects that have no definition in `bin/data/kdenlive/effects/` (check there before using one).
- Clip audio from the generator is quiet (~−36 dB mean): +12 dB clip gain.

## Episodes
- ep01 sc01 "umbrella" (2026-12-05): v1 graded render. Generator misses vs prompt: black (not clear) umbrella, umbrella already over Gab at 0 s (no lift beat), shoulder not visibly soaked.
