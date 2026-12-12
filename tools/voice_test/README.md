# Voice test

`run_voice.py` voices a saved narration (`run3_narration.json`, the 63 scenes of run 3) with one TTS
engine. The `Maya voice test` workflow runs it with `maya_modal` on a GitHub runner, after deploying
`bvg/modal_maya.py` to Modal, and force-pushes `narration.mp3` and `timing.json` to the
`voice-test-results` branch. It runs on every change in this folder, in `bvg/modal_maya.py` or in the
workflow file. It needs the `MODAL_TOKEN_ID` and `MODAL_TOKEN_SECRET` repository secrets.
