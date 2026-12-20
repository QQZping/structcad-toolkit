param([switch]$Restart, [string]$Python = $env:STRUCTCAD_PYTHON)
# Run non-elevated: ensures the elevated UI agent is alive (starts via UAC + scheduled task).
$url = if ($env:STRUCTCAD_UIA_URL) { $env:STRUCTCAD_UIA_URL.TrimEnd("/") } else { "http://127.0.0.1:8765" }
if (-not $Restart) {
    try {
        $r = Invoke-WebRequest "$url/ping" -UseBasicParsing -TimeoutSec 2
        if ($r.StatusCode -eq 200) { Write-Output "agent already alive: $($r.Content)"; exit 0 }
    } catch {}
}
$here = $PSScriptRoot
Remove-Item (Join-Path $here "agent_ping.txt") -ErrorAction SilentlyContinue
$argList = @("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", (Join-Path $here "start_agent.ps1"))
if ($Python) { $argList += @("-Python", $Python) }
Start-Process powershell -Verb RunAs -ArgumentList $argList -Wait
Start-Sleep -Milliseconds 800
Get-Content (Join-Path $here "agent_ping.txt") -ErrorAction SilentlyContinue
try { (Invoke-WebRequest "$url/ping" -UseBasicParsing -TimeoutSec 3).Content } catch { "ping fail: $($_.Exception.Message)" }
