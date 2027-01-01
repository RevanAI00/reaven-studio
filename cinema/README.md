# REAVEN Cinema

Use a clean working directory with Python 3.11 and install cinema/requirements.txt in a virtual environment. Run python cinema/produce.py demo to generate a draft using the local script. Edge TTS receives the narration text. Run python cinema/test_produce.py for offline response checks.

The renderer animates a Blender scene, then draws depth-sorted shaded ellipsoids on the CPU. The background is procedural. The saved .blend holds the rig geometry and camera, not the final composite. The pilot uses sentence timing with approximate phrase breaks. New takes group word timings into short captions.

On the default branch the workflow checks for approval every day at 05:17 Riyadh. Keep REAVEN_PILOT_APPROVED unset until the owner approves the sample. REAVEN_FREE_RUNNER_CONFIRMED and REAVEN_FREE_GEMINI_CONFIRMED require verified free usage with spending blocked. All three must be true for the daily batch. Only age-encrypted review files are uploaded. Keep the identity file outside the repository and backed up privately. Extract the Actions artifact and use python cinema/review.py open --key /private/path/reaven-review.key --file review.age to obtain review.zip. No upload to social platforms is implemented.

Each batch contains a reflection on Al-Kahf 60–66, a motivational parable and a Moon fact. Review the script against the included link and verify narration before use. Gemini can drift from the brief. The same visual setting and source topics recur until additional storyboards and source cards are added.

