# REAVEN Cinema

Use a clean working directory with Python 3.11 and install cinema/requirements.txt in a virtual environment. Run python cinema/produce.py demo to generate a draft using the local script. Edge TTS receives the narration text. Run python cinema/test_produce.py for offline response checks.

The renderer animates a Blender scene, then draws depth-sorted shaded ellipsoids on the CPU. The background is procedural. The saved .blend holds the rig geometry and camera, not the final composite. The pilot uses sentence timing with approximate phrase breaks. New takes group word timings into short captions.

Daily drafts run at 18:00 Riyadh on public standard runners. Changes to the publisher run offline checks only. Unless REAVEN_FREE_GEMINI_CONFIRMED is true and GEMINI_API_KEY is configured, the rotating local library supplies the narration. Review artifacts are encrypted before upload. Keep the identity file outside the repository and backed up privately. Extract the Actions artifact and use python cinema/review.py open --key /private/path/reaven-review.key --file review.age to obtain review.zip. 

Each batch contains a Quranic reflection, a motivational parable and a Moon fact. Review the script against the included link and verify narration before use. Gemini can drift from the brief. Each category rotates through ten scripts over ten days. The cracked jar story adds clay pots and roadside flowers to the shared setting.


## Delivery
Only scheduled runs on main submit curated clips. Set REAVEN_PAUSE_PUBLISH=true as an Actions variable to suspend sending while preserving drafts. Manual dispatch never publishes. Add BUFFER_API_KEY to repository Actions secrets after connecting only the approved @reavenmedia TikTok and professional Instagram accounts. Check public audience and comments on the platforms before connecting. Buffer uses their defaults. For YouTube use an installed Desktop OAuth client with the YouTube Data API v3 enabled and the youtube.upload and youtube.readonly scopes. Run authorize_youtube.py locally with the downloaded desktop JSON and authenticated GitHub CLI. Never commit or paste credentials in chat. The script writes YOUTUBE_OAUTH_JSON via stdin to gh secret set after checking the channel.

A tag per script and destination reserves delivery before submission. If submission times out, inspect the account before manually clearing a reservation. Submission does not prove public visibility. The cracked jar story is already published. Once the remaining 29 scripts are used, production continues but new posts need fresh scripts. Gemini-generated texts outside the library remain drafts.
