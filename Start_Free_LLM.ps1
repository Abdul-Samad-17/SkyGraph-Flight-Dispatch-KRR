param(
    [ValidateSet('gemini','groq')][string]$Provider = 'gemini',
    [switch]$Compare,
    [string]$Resume = ''
)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$skyGraphPython = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $skyGraphPython)) {
    throw 'Create the project .venv and install requirements.txt first. See README.md.'
}
$env:LLM_PROVIDER = $Provider
$skyGraphKeyVariable = if ($Provider -eq 'gemini') { 'GEMINI_API_KEY' } else { 'GROQ_API_KEY' }
$skyGraphSecret = Read-Host "$Provider API key (hidden input)" -AsSecureString
[Environment]::SetEnvironmentVariable($skyGraphKeyVariable, [System.Net.NetworkCredential]::new('', $skyGraphSecret).Password, 'Process')
Remove-Variable skyGraphSecret
try {
    $skyGraphSuggestion = if ($Provider -eq 'gemini') { 'gemini-3.5-flash-lite' } else { '' }
    $skyGraphModel = Read-Host "Model ID available on your FREE plan [$skyGraphSuggestion]"
    if ([string]::IsNullOrWhiteSpace($skyGraphModel)) { $skyGraphModel = $skyGraphSuggestion }
    if ([string]::IsNullOrWhiteSpace($skyGraphModel)) { throw 'Select a model from your provider console.' }
    $env:LLM_MODEL = $skyGraphModel
    $env:LLM_REQUEST_INTERVAL = if ($Provider -eq 'gemini') { '13' } else { '3' }
    Write-Host 'Uses your selected account quota. The program does not enable billing or switch providers.'
    if ($Compare) {
        if ($Resume) { & $skyGraphPython src/grounded_qa.py --compare --live --resume $Resume }
        else { & $skyGraphPython src/grounded_qa.py --compare --live }
    } else { & $skyGraphPython src/dashboard.py --open }
} finally {
    [Environment]::SetEnvironmentVariable($skyGraphKeyVariable, $null, 'Process')
}
