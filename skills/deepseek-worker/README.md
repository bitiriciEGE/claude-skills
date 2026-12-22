# DeepSeek Worker for AI-Hub

MCP clients such as Claude Desktop can share the same local MCP worker. The user can choose the primary brain and helpers per task and disable DeepSeek in any prompt. See SKILL.md for routing and review.

1. Open Windows Credential Manager and choose Windows Credentials, then Add a generic credential. Set the address to AI-Hub/DeepSeek, username to deepseek, and password to the DeepSeek API key. The worker reads this entry under the current Windows user account. For development tools it can alternatively use a process-scoped DEEPSEEK_API_KEY.
2. Start or restart the desktop client and check for the deepseek_worker tools preprocess and produce.
3. For file inputs, the active brain stages only selected files under <AI_HUB>/deepseek-worker/input/<job_id>. Calls pass paths relative to that job directory. Files outside it and private credential paths are rejected. Standalone produce tasks can omit files.
4. Use a single shared job ID and a stable ID for each distinct subtask. <AI_HUB>/deepseek-worker/state stores the shared attempt ledger and generated artifacts. An API request sends selected input text and task details to DeepSeek. Review the referenced source or check the generated artifact locally.

Run the offline suite from the package directory with python -B -m unittest -v test_worker.py. Run the server locally with worker.py --root <input-dir> --state <state-dir> --job-folders mcp. Use the same three path and mode arguments when you register the server in your MCP client. AI_HUB is an environment variable that defaults to ~/ai-hub. The code only calls the live provider on preprocess or produce requests that pass validation.

MCP 1.1 submits in the background. Poll get_result(job_id, subtask_id, wait_seconds=5).
Each poll waits at most five seconds. Two MCP subprocess slots are shared per state directory.
Queued jobs expire after 300 seconds, running children are stopped after 120 seconds.
The next query detects stale leases after an unclean shutdown. It never replays requests.
jobs.sqlite3 stores stages and final receipts. Reusing an ID pair returns its original receipt.
The existing attempts.sqlite3 remains the provider attempt guard. CLI operations stay synchronous.
