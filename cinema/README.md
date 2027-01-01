# REAVEN Cinema

Use a clean working directory with Python 3.11 and install cinema/requirements.txt in a virtual environment. Run python cinema/produce.py demo to generate a draft using the local script. Edge TTS receives the narration text. Run python cinema/test_produce.py for offline response checks.

The renderer animates a Blender scene, then draws depth-sorted shaded ellipsoids on the CPU. The background is procedural. The saved .blend holds the rig geometry and camera, not the final composite. The pilot uses sentence timing with approximate phrase breaks. New takes group word timings into short captions.

Daily drafts run at 05:17 Riyadh on public standard runners. Changing the workflow on main also tests the batch. Unless REAVEN_FREE_GEMINI_CONFIRMED is true and GEMINI_API_KEY is configured, the rotating local library supplies the narration. Only age-encrypted review files are uploaded. Keep the identity file outside the repository and backed up privately. Extract the Actions artifact and use python cinema/review.py open --key /private/path/reaven-review.key --file review.age to obtain review.zip. No upload to social platforms is implemented.

Each batch contains a Quranic reflection, a motivational parable and a Moon fact. Review the script against the included link and verify narration before use. Gemini can drift from the brief. Each category rotates through ten scripts over ten days. The cracked jar story adds clay pots and roadside flowers to the shared setting.

