RoName — Roblox username finder

LOCAL (Windows / Mac / Linux)
1. Install Python 3 if necessary.
2. Extract this ZIP and open a terminal in the extracted folder.
3. Run python server.py (or python3 server.py on Mac/Linux).
4. Open http://localhost:8000 in your browser.
No external Python packages or Roblox credentials required.

PHONE / HOSTED
The HTML requires the included Python backend for Roblox API calls.
Deploy the two files to a Python web host. Set HOST=0.0.0.0; use the host's PORT environment variable and start command python server.py. For Render, a blueprint is included. Free-plan availability and signup requirements may vary. Open the deployed site's URL on your phone. The app does not itself host a public URL.

The app checks batches of up to ten names once per second, subject to network latency and rate limits. It uses a fixed example date for the username validation query; it does not collect your birthday, log in or change your account. Rate-limited requests trigger a cooldown. Availability is not a reservation. Unknowns are not counted as free. For personal use; do not circumvent Roblox rate limits.
