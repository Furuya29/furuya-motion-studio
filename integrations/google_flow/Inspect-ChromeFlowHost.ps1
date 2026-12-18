# Read-only Windows inventory, not a launcher or a PCRA provider.
# Run only under an existing authorized PCRA scope after queue reconciliation.
# Output is private host evidence: do not publish raw results in this public repo.
[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
$paths = @()
foreach ($root in @($env:ProgramFiles, ${env:ProgramFiles(x86)}, $env:LOCALAPPDATA)) {
    if ($root) { $paths += Join-Path $root 'Google\Chrome\Application\chrome.exe' }
}
foreach ($key in @(
    'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe',
    'HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe',
    'HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe'
)) {
    if (Test-Path -LiteralPath $key) {
        $value = (Get-Item -LiteralPath $key).GetValue('')
        if ($value -is [string] -and $value -match '^[A-Za-z]:\\' -and
            [IO.Path]::GetFileName($value) -ieq 'chrome.exe') { $paths += $value }
    }
}
$found = @(
    $paths | Sort-Object -Unique | ForEach-Object {
        if (Test-Path -LiteralPath $_ -PathType Leaf) {
            $file = Get-Item -LiteralPath $_
            [pscustomobject]@{
                path = $file.FullName
                version = $file.VersionInfo.ProductVersion
                reparse_point = [bool]($file.Attributes -band [IO.FileAttributes]::ReparsePoint)
            }
        }
    }
)
$chrome = @(Get-Process -Name chrome -ErrorAction SilentlyContinue)
$opera = @(Get-Process -Name opera -ErrorAction SilentlyContinue)
$listenerState = 'UNAVAILABLE'
$loopback = 0
$other = 0
if (Get-Command Get-NetTCPConnection -ErrorAction SilentlyContinue) {
    try {
        $ids = @($chrome | ForEach-Object { $_.Id })
        $listeners = @(Get-NetTCPConnection -State Listen -ErrorAction Stop |
            Where-Object { $ids -contains $_.OwningProcess })
        $loopback = @($listeners | Where-Object { $_.LocalAddress -in @('127.0.0.1','::1') }).Count
        $other = $listeners.Count - $loopback
        $listenerState = 'OBSERVED_NOT_CDP_ATTESTATION'
    } catch { $listenerState = 'UNAVAILABLE' }
}
[pscustomobject]@{
    schema = 1
    status = 'CHROME_INVENTORY_READONLY'
    chrome_candidates = $found
    chrome_processes = $chrome.Count
    opera_processes = $opera.Count
    chrome_listener_observation = $listenerState
    chrome_loopback_listeners = $loopback
    chrome_other_listeners = $other
    dedicated_profile_verified = $false
    cdp_identity_verified = $false
    login_verified = $false
    browser_launched = $false
    credits_spent = 0
    generation_dispatched = $false
} | ConvertTo-Json -Depth 5 -Compress
