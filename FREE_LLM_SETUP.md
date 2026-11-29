# Free tier LLM setup for SkyGraph

Gemini and Groq are integrated into routing, formal questions, unseen-question answers and the twenty-call comparison. Anthropic remains available. No extra Python SDK is needed. Free tier means limited account/model quota, not unlimited usage or a guarantee that a paid account will be free.

## Recommended Gemini setup

1. Open https://aistudio.google.com/api-keys, sign in yourself, and create an API key for a project on the Free tier. No billing upgrade is needed for this project's supported free-tier use. Check your account's model access and quota. Do not send your key in chat or commit it.
2. Google currently lists gemini-3.5-flash-lite input/output as free of charge on the Free tier. Confirm it is available in your own account. Google may use free-tier prompts/responses to improve products; send only this academic dataset.
3. Open PowerShell in the SkyGraph folder and run these commands. Key input is hidden:

```powershell
$env:LLM_PROVIDER = 'gemini'
$skyGraphSecret = Read-Host 'Gemini API key' -AsSecureString
$env:GEMINI_API_KEY = [System.Net.NetworkCredential]::new('', $skyGraphSecret).Password
Remove-Variable skyGraphSecret
$env:LLM_MODEL = 'gemini-3.5-flash-lite'
$env:LLM_REQUEST_INTERVAL = '13'
.\.venv\Scripts\python.exe src/llm.py
.\.venv\Scripts\python.exe src/dashboard.py --open
```

The status command prints provider/model/configuration only; it does not test a generation call. Keep the dashboard terminal open. In Knowledge explorer enable Use configured language model. In Evaluation studio use Run 20 model calls.

Alternatively double-click Start_Free_LLM.cmd. It opens the Gemini dashboard after hidden key entry and model selection. It does not save the key. If Windows blocks local script execution, use the direct commands above without changing execution policy.

## Run and resume the actual comparison

In the configured terminal, stop the dashboard with Ctrl+C if necessary, then:

```powershell
.\.venv\Scripts\python.exe src/grounded_qa.py --compare --live
```

Twenty new requests are needed for a fresh run. Default pacing is 13 seconds between Gemini requests (roughly four to five minutes for twenty calls plus inference time), and three seconds for Groq. Account limits can be lower; adjust LLM_REQUEST_INTERVAL based on your actual dashboard quota. This variable must be 0..60 seconds. The client never enables billing, changes account plans or falls back to another provider.

On a quota/transport failure, the run checkpoints its actual successes and pauses remaining calls instead of repeatedly consuming quota. Keep the printed run directory. After quota/network recovery, resume with the SAME provider, model, dataset and prompts:

```powershell
.\.venv\Scripts\python.exe src/grounded_qa.py --compare --live --resume 'Results/llm_comparison/run-YOUR-EXACT-RUN-DIRECTORY'
```

Successful calls are reused and only missing/failed calls are made again. Never change providers mid-experiment. If switching to Groq, start a separate fresh run. The report records provider, requested model, returned model versions, prompts, usage and scores. Mixed returned model versions do not count as a complete same-model comparison. HTTP errors/quotas are not scored as model answers.

## If Gemini is unavailable use Groq

Groq is distinct from xAI's Grok. Create your own free-plan API key at https://console.groq.com/keys. Select a currently available text-generation model from your console; free-plan limits vary by model/account.

```powershell
$env:LLM_PROVIDER = 'groq'
$skyGraphSecret = Read-Host 'Groq API key' -AsSecureString
$env:GROQ_API_KEY = [System.Net.NetworkCredential]::new('', $skyGraphSecret).Password
Remove-Variable skyGraphSecret
.\.venv\Scripts\python.exe src/llm.py --models
$env:LLM_MODEL = Read-Host 'Model ID available on your Groq free plan'
$env:LLM_REQUEST_INTERVAL = '3'
.\.venv\Scripts\python.exe src/dashboard.py --open
```

The --models command lists account-accessible model IDs, not their prices. Confirm Free plan eligibility separately in your provider console. Gemini supports the same --models command after GEMINI_API_KEY is configured. Model listing does not run a generation. For the launcher use `./Start_Free_LLM.ps1 -Provider groq`; add -Compare for comparison mode, or -Resume with an exact prior directory to resume that provider's comparison.

## Report and demo

Use the complete actual run for all ten questions. Provider selection does not change the dataset, expected answers, proof rules or scoring. Both A/B settings use the same model/configuration; B alone receives the retrieved graph evidence. Structured JSON mode is requested for both A/B calls on Gemini/Groq; unseen-question prose remains text. Pacing affects throughput, so report observed elapsed time rather than claiming a fair latency comparison.

See LIVE_DEMO_AND_SCREENSHOTS.md for report insertion. The existing filename 13_anthropic_comparison.jpg is retained for compatibility; it can show the actual Gemini or Groq experiment and does not require Anthropic. No real model measurements are claimed until your key works and twenty actual responses are saved.

## Troubleshooting

- 429: quota exhausted or request/token rate too high. Inspect your account limits, wait for reset and resume the same run. Do not enable paid billing just to complete a free run.
- 400/404: choose a model ID actually available to your account; list models and check supported generation/JSON mode. Start a new run if changing models.
- 401/403: check the selected provider's key, account eligibility, API restrictions and region access.
- Offline KG answers: restart the server in the SAME configured terminal and enable the live model checkbox.
- Paused comparison: use its printed --resume command. Saved expected rows are not substitutes for missing model output.
- Legacy Anthropic: explicitly set LLM_PROVIDER=anthropic, ANTHROPIC_API_KEY and LLM_MODEL. That service may be paid; there is no automatic fallback to it.

Official sources checked 29 November 2026:

- Gemini pricing: https://ai.google.dev/gemini-api/docs/pricing#gemini-3.5-flash-lite
- Gemini generateContent API: https://ai.google.dev/api/generate-content
- Groq free-plan limits: https://console.groq.com/docs/rate-limits
- Groq API compatibility: https://console.groq.com/docs/openai
