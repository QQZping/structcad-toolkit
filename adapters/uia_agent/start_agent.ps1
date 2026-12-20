param(
    [string]$Python = $env:STRUCTCAD_PYTHON,
    [string]$Agent = "",
    [string]$TaskName = "StructCadUiaAgent"
)
# Run elevated (via ensure_agent.ps1 or manually in an admin shell).
# Registers a scheduled task with RunLevel=Highest so the agent survives UAC and can
# operate high-integrity windows (GSCAD / GSSAP / Revit etc.).
$ErrorActionPreference = "Stop"
if (-not $Agent) { $Agent = Join-Path $PSScriptRoot "agent.py" }
if (-not $Python) {
    $cmd = Get-Command pythonw.exe -ErrorAction SilentlyContinue
    if ($cmd) { $Python = $cmd.Source } else {
        $cmd = Get-Command python.exe -ErrorAction SilentlyContinue
        if ($cmd) { $Python = $cmd.Source } else { throw "python not found; set STRUCTCAD_PYTHON" }
    }
}
Get-CimInstance Win32_Process -Filter "Name='python.exe' OR Name='pythonw.exe'" |
    Where-Object { $_.CommandLine -like "*uia_agent*agent.py*" -or $_.CommandLine -like "*$TaskName*" } |
    ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
$action = New-ScheduledTaskAction -Execute $Python -Argument "`"$Agent`"" -WorkingDirectory $PSScriptRoot
$principal = New-ScheduledTaskPrincipal -UserId "$env:USERDOMAIN\$env:USERNAME" -LogonType Interactive -RunLevel Highest
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -ExecutionTimeLimit ([TimeSpan]::Zero)
Register-ScheduledTask -TaskName $TaskName -Action $action -Principal $principal -Settings $settings -Force | Out-Null
Start-ScheduledTask -TaskName $TaskName
Start-Sleep -Seconds 2
$url = if ($env:STRUCTCAD_UIA_URL) { $env:STRUCTCAD_UIA_URL.TrimEnd("/") } else { "http://127.0.0.1:8765" }
$out = Join-Path $PSScriptRoot "agent_ping.txt"
try {
    (Invoke-WebRequest "$url/ping" -UseBasicParsing -TimeoutSec 3).Content | Out-File $out -Encoding utf8
} catch {
    "ping fail: $($_.Exception.Message)" | Out-File $out -Encoding utf8
}
