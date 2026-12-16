#Requires -Version 5.1
<#
.SYNOPSIS
    Horizon Link Doctor - one-pass diagnostic for Meta Horizon Link (PC VR streaming).

.DESCRIPTION
    Runs every Horizon Link system check in a single pass and prints a structured
    two-section report: a compact Summary (PASS/WARN/FAIL per check) followed by
    a Detail section with raw logs, device properties, and configuration dumps
    that a developer or AI coding agent can reference for root-cause analysis.

    Checks: USB device detection, adb/metavr device, device info (model,
    firmware, battery, USB speed), VR processes, OVRService, the active OpenXR
    runtime, Meta PC app version, GPU / laptop Optimus, HAGS, VBS/memory
    integrity, Hyper-V, network profile (Air Link), firewall rules, USB
    selective suspend, Oculus Debug Tool overrides, streaming handshake, Unity
    OpenXR init, OVR runtime logs, and the Meta app install.

    Each problem is tagged with the section to consult in the bundled reference:
    references/quest-link-troubleshooting.md in this skill's directory (the parent of this script's folder).

.PARAMETER Json
    Emit results as JSON instead of the human-readable report.

.NOTES
    Windows + PowerShell only (Horizon Link is a Windows PC app). Read-only: it
    inspects state and never changes settings. Runs without admin; a few checks
    report more detail when elevated. Degrades gracefully when adb or the Unity
    log are absent. Prefers metavr over raw adb when available.

.EXAMPLE
    & "$HOME/.agents/skills/hz-quest-link/scripts/quest-link-doctor.ps1"

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File quest-link-doctor.ps1 -Json
#>
[CmdletBinding()]
param([switch]$Json)

$ErrorActionPreference = 'SilentlyContinue'
$results = New-Object System.Collections.Generic.List[object]
$detail = New-Object System.Collections.Generic.List[string]

function Add-Result {
    param(
        [ValidateSet('PASS', 'WARN', 'FAIL', 'INFO')] [string]$Status,
        [string]$Check,
        [string]$Detail,
        [string]$Section = ''
    )
    $results.Add([pscustomobject]@{
            Status  = $Status
            Check   = $Check
            Detail  = $Detail
            Section = $Section
        })
}

function Add-Detail {
    param([string]$Header, [string[]]$Lines)
    $detail.Add("--- $Header ---")
    foreach ($l in $Lines) { $detail.Add($l) }
    $detail.Add('')
}

$hasMetavr = [bool](Get-Command metavr -ErrorAction SilentlyContinue)
$hasAdb = $hasMetavr -or [bool](Get-Command adb -ErrorAction SilentlyContinue)
$hasDevice = $false

function Invoke-Adb {
    param([string[]]$Arguments, [switch]$IncludeErrors)
    if ($hasMetavr) {
        $command = 'metavr'
        $Arguments = @('adb') + $Arguments
    }
    else {
        $command = 'adb'
    }
    if ($IncludeErrors) {
        & $command @Arguments 2>&1
    }
    else {
        & $command @Arguments 2>$null
    }
}

# ===================================================================
# SUMMARY CHECKS
# ===================================================================

# --- 1. USB device detection (Windows PnP) ---
try {
    $pnp = Get-PnpDevice -FriendlyName '*Quest*', '*Oculus*', '*Meta*' -ErrorAction Stop |
        Where-Object { $_.Class -ne 'SoftwareDevice' }
    if ($pnp) {
        $ok = $pnp | Where-Object { $_.Status -eq 'OK' }
        if ($ok) {
            Add-Result PASS 'USB device' ((($ok | Select-Object -First 3 | ForEach-Object FriendlyName) -join '; '))
        }
        else {
            Add-Result WARN 'USB device' ('Present but not OK: ' + (($pnp | Select-Object -First 2 | ForEach-Object Status) -join ', ')) '1'
        }
    }
    else {
        Add-Result FAIL 'USB device' 'No Quest/Oculus/Meta PnP device found' '1'
    }
    $usbDetail = @($pnp | ForEach-Object { "$($_.Status)  $($_.Class)  $($_.FriendlyName)  [$($_.InstanceId)]" })
    if ($usbDetail) { Add-Detail 'USB PnP devices' $usbDetail }
}
catch {
    Add-Result INFO 'USB device' 'Get-PnpDevice unavailable (skipped)'
}

# USB controller types (xHCI = USB 3.0+)
$usbControllers = @(Get-PnpDevice -Class USB -Status OK -ErrorAction SilentlyContinue |
        Where-Object { $_.FriendlyName -match 'Host Controller|Root Hub|xHCI|eXtensible' } |
        ForEach-Object FriendlyName)
if ($usbControllers) {
    $has3 = $usbControllers | Where-Object { $_ -match 'xHCI|eXtensible|USB 3' }
    if ($has3) {
        Add-Result INFO 'USB controllers' "USB 3.0+ available ($(@($has3).Count) xHCI controller(s))"
    }
    else {
        Add-Result WARN 'USB controllers' 'No USB 3.0 (xHCI) controllers found - Link requires USB 3.0 for full bandwidth' '1'
    }
    Add-Detail 'USB controllers' $usbControllers
}

# --- 2. adb device (prefers metavr which embeds its own adb client) ---
if ($hasAdb) {
    $adbOut = Invoke-Adb 'devices'
    $adbExit = $LASTEXITCODE
    if ($adbExit -ne 0) {
        Add-Result FAIL 'adb device' "ADB device listing failed (exit $adbExit)" '1'
    }
    elseif (-not ($adbOut | Select-String -Pattern "^[^`t]+`t\S+")) {
        Add-Result FAIL 'adb device' 'adb devices is empty' '1'
    }
    else {
        # Use the same shell route as the probes below, including its target selection.
        $marker = 'quest-link-doctor-ready'
        $probe = Invoke-Adb -Arguments @('shell', 'echo', $marker) -IncludeErrors
        $probeExit = $LASTEXITCODE
        if ($probeExit -eq 0 -and $probe -contains $marker) {
            $hasDevice = $true
            Add-Result PASS 'adb device' 'Selected device is authorized'
        }
        elseif (($probe -join "`n") -match '\bunauthorized\b') {
            Add-Result FAIL 'adb device' 'Selected device unauthorized - accept the USB debugging prompt on the device' '1'
        }
        else {
            Add-Result FAIL 'adb device' "Could not open a shell on the selected device (exit $probeExit). Check the device selection and connection." '1'
        }
        Add-Detail 'ADB selected-device shell check' @($probe | ForEach-Object { $_.ToString() })
    }
    Add-Detail 'adb devices' @($adbOut)
}
else {
    Add-Result INFO 'adb device' 'adb/metavr not on PATH (install Android platform-tools or metavr)'
}

# --- 2b. Device info (when connected) ---
if ($hasDevice) {
    $model = (Invoke-Adb 'shell', 'getprop', 'ro.product.model') | Select-Object -First 1
    $firmware = (Invoke-Adb 'shell', 'getprop', 'ro.build.display.id') | Select-Object -First 1
    $serial = (Invoke-Adb 'shell', 'getprop', 'ro.serialno') | Select-Object -First 1
    $battRaw = Invoke-Adb 'shell', 'dumpsys', 'battery'
    $battLevel = ($battRaw | Select-String 'level:' | ForEach-Object { ($_ -split ':')[-1].Trim() }) | Select-Object -First 1
    $battStatus = ($battRaw | Select-String 'status:' | ForEach-Object { ($_ -split ':')[-1].Trim() }) | Select-Object -First 1
    $battStatusText = switch ($battStatus) { '2' { 'Charging' } '3' { 'Discharging' } '5' { 'Full' } default { "status=$battStatus" } }

    if ($model) {
        Add-Result INFO 'Device' "$model (firmware: $firmware)"
    }
    if ($battLevel) {
        if ([int]$battLevel -le 20) {
            Add-Result WARN 'Battery' "${battLevel}% ($battStatusText) - low battery causes throttling and disconnects" '4'
        }
        else {
            Add-Result PASS 'Battery' "${battLevel}% ($battStatusText)"
        }
    }

    # USB link speed (USB 2.0 vs 3.0)
    $usbSpeed = (Invoke-Adb 'shell', 'cat', '/sys/class/udc/*/current_speed') | Select-Object -First 1
    if (-not $usbSpeed) {
        $usbSpeed = (Invoke-Adb 'shell', 'getprop', 'sys.usb.speed') | Select-Object -First 1
    }
    if ($usbSpeed) {
        if ($usbSpeed -match 'super|5000|10000|20000') {
            Add-Result PASS 'USB speed' "USB 3.0 ($usbSpeed)"
        }
        elseif ($usbSpeed -match '480|high') {
            Add-Result WARN 'USB speed' "USB 2.0 ($usbSpeed) - use a USB 3.0 cable and port for full Link quality" '1'
        }
        else {
            Add-Result INFO 'USB speed' $usbSpeed
        }
    }

    # Device storage
    $dfOut = Invoke-Adb 'shell', 'df', '-h', '/data'
    $dfLine = $dfOut | Select-String '/data' | Select-Object -First 1
    if ($dfLine) {
        Add-Result INFO 'Storage' ($dfLine.ToString().Trim())
    }

    # Collect device props for detail
    $hProps = @(
        "Model:    $model"
        "Firmware: $firmware"
        "Serial:   $serial"
        "Battery:  ${battLevel}% ($battStatusText)"
        "USB:      $usbSpeed"
    )
    Add-Detail 'Device' $hProps
    if ($battRaw) { Add-Detail 'dumpsys battery' @($battRaw) }
}

# --- 3. VR processes ---
$procNames = @(Get-Process | Where-Object { $_.ProcessName -match 'OVR|Oculus' } |
        Select-Object -ExpandProperty ProcessName -Unique)
$required = 'OVRServer_x64', 'OVRServiceLauncher'
$missing = $required | Where-Object { $procNames -notcontains $_ }
if (-not $missing) {
    Add-Result PASS 'VR processes' (($procNames | Sort-Object) -join ', ')
}
elseif ($procNames) {
    Add-Result WARN 'VR processes' ('Running: ' + (($procNames | Sort-Object) -join ', ') + ' | Missing: ' + ($missing -join ', ')) '3'
}
else {
    Add-Result FAIL 'VR processes' 'No OVR/Oculus processes - launch the Meta Horizon Link app' '3'
}
$procDetail = @(Get-Process | Where-Object { $_.ProcessName -match 'OVR|Oculus' } |
        Select-Object ProcessName, Id, @{N = 'MemMB'; E = { [math]::Round($_.WorkingSet64 / 1MB, 1) } } |
        ForEach-Object { "$($_.ProcessName)  PID=$($_.Id)  Mem=$($_.MemMB)MB" })
if ($procDetail) { Add-Detail 'VR processes' $procDetail }

# --- 4. OVRService ---
$svc = Get-Service OVRService -ErrorAction SilentlyContinue
if ($svc) {
    if ($svc.Status -eq 'Running') {
        Add-Result PASS 'OVRService' "Running (StartType: $($svc.StartType))"
    }
    else {
        Add-Result WARN 'OVRService' "$($svc.Status) (StartType: $($svc.StartType)) - restart it" '7'
    }
}
else {
    Add-Result INFO 'OVRService' 'Service not found (older runtime or not installed)'
}

# --- 5. OpenXR runtime ---
try {
    $rt = (Get-ItemProperty 'HKLM:\SOFTWARE\Khronos\OpenXR\1' -Name ActiveRuntime -ErrorAction Stop).ActiveRuntime
    if ($rt -match 'oculus_openxr_64') {
        Add-Result PASS 'OpenXR runtime' "Meta Horizon Link ($rt)"
    }
    elseif ($rt -match 'simulator') {
        Add-Result FAIL 'OpenXR runtime' "Meta XR Simulator active ($rt)" '5'
    }
    elseif ($rt -match 'steam') {
        Add-Result FAIL 'OpenXR runtime' "SteamVR active ($rt)" '5'
    }
    else {
        Add-Result WARN 'OpenXR runtime' "Unrecognized runtime ($rt)" '5'
    }
}
catch {
    Add-Result WARN 'OpenXR runtime' 'No ActiveRuntime registry value - no OpenXR runtime registered' '5'
}
# Also check WOW6432Node (32-bit apps can read this)
try {
    $rt32 = (Get-ItemProperty 'HKLM:\SOFTWARE\WOW6432Node\Khronos\OpenXR\1' -Name ActiveRuntime -ErrorAction Stop).ActiveRuntime
    Add-Detail 'OpenXR registry' @("64-bit: $rt", "32-bit (WOW6432Node): $rt32")
}
catch {
    if ($rt) { Add-Detail 'OpenXR registry' @("64-bit: $rt", "32-bit (WOW6432Node): not set") }
}

# --- 5b. Meta PC app version ---
$metaAppVer = $null
$oculusPath = "$env:ProgramFiles\Oculus"
$metaPath = "$env:ProgramFiles\Meta Horizon"
foreach ($p in @($metaPath, $oculusPath)) {
    $verFile = Join-Path $p 'OculusDash.exe'
    if (Test-Path $verFile) {
        $vi = (Get-Item $verFile -ErrorAction SilentlyContinue).VersionInfo
        if ($vi) { $metaAppVer = $vi.FileVersion; break }
    }
    $verFile2 = Join-Path $p 'Support\oculus-runtime\OVRServer_x64.exe'
    if (Test-Path $verFile2) {
        $vi = (Get-Item $verFile2 -ErrorAction SilentlyContinue).VersionInfo
        if ($vi) { $metaAppVer = $vi.FileVersion; break }
    }
}
if ($metaAppVer) {
    Add-Result INFO 'PC app ver' "Meta Horizon Link $metaAppVer"
    if ($firmware) {
        $pcMajor = ($metaAppVer -split '\.')[0]
        $hsMajor = if ($firmware -match '(\d+)') { $Matches[1] } else { '' }
        if ($pcMajor -and $hsMajor -and $pcMajor -ne $hsMajor) {
            Add-Result WARN 'Version match' "PC app v$pcMajor vs device firmware v$hsMajor - major version mismatch" '9'
        }
    }
}
else {
    Add-Result INFO 'PC app ver' 'Could not determine Meta app version'
}

# --- 6. GPU / Optimus ---
$gpus = @(Get-CimInstance Win32_VideoController -ErrorAction SilentlyContinue |
        Where-Object { $_.Name -and $_.Name -notmatch 'Basic|Remote|Virtual|Meta|Parsec' })
if ($gpus) {
    foreach ($g in $gpus) {
        # AdapterRAM is a DWORD — overflows above 4GB; qwdAdapterRAM (Win10+) is accurate
        $ramBytes = if ($g.PSObject.Properties['qwdAdapterRAM'] -and $g.qwdAdapterRAM) { $g.qwdAdapterRAM } elseif ($g.AdapterRAM) { $g.AdapterRAM } else { 0 }
        $vram = if ($ramBytes) { [math]::Round($ramBytes / 1GB, 1) } else { '?' }
        Add-Result INFO 'GPU' "$($g.Name) (driver $($g.DriverVersion), ${vram}GB VRAM)"
    }
    $hasNvidia = $gpus | Where-Object { $_.Name -match 'NVIDIA' }
    $hasIntegrated = $gpus | Where-Object { $_.Name -match 'Intel.*(UHD|Iris|HD Graphics)|AMD.*Radeon\(TM\) Graphics|Vega \d' }
    if ($hasNvidia -and $hasIntegrated) {
        Add-Result WARN 'GPU' 'Discrete NVIDIA + integrated GPU present - laptop Optimus may route Link to the wrong GPU' '8'
    }
    $gpuDetail = @($gpus | ForEach-Object {
            $rb = if ($_.PSObject.Properties['qwdAdapterRAM'] -and $_.qwdAdapterRAM) { $_.qwdAdapterRAM } elseif ($_.AdapterRAM) { $_.AdapterRAM } else { 0 }
            $vr = if ($rb) { [math]::Round($rb / 1GB, 1) } else { '?' }
            "$($_.Name)  driver=$($_.DriverVersion)  VRAM=${vr}GB  status=$($_.Status)  compat=$($_.AdapterCompatibility)"
        })
    Add-Detail 'GPU' $gpuDetail
}
else {
    Add-Result INFO 'GPU' 'No video controller info'
}

# --- 6b. Hardware Accelerated GPU Scheduling (HAGS) ---
try {
    $hags = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\GraphicsDrivers' -Name HwSchMode -ErrorAction Stop).HwSchMode
    if ($hags -eq 2) {
        Add-Result WARN 'HAGS' 'Hardware Accelerated GPU Scheduling is ON - can cause VR stutter; disable in Display settings if Link lags' '7'
    }
    else {
        Add-Result PASS 'HAGS' 'Hardware Accelerated GPU Scheduling is off'
    }
}
catch {
    Add-Result INFO 'HAGS' 'Could not read HAGS setting (likely off)'
}

# --- 6c. Virtualization-Based Security (VBS) / Memory Integrity ---
try {
    $devGuard = Get-CimInstance -ClassName Win32_DeviceGuard -Namespace root\Microsoft\Windows\DeviceGuard -ErrorAction Stop
    if ($devGuard.VirtualizationBasedSecurityStatus -eq 2) {
        Add-Result WARN 'VBS' 'Virtualization-Based Security is running - 5-10% perf overhead for VR' '7'
    }
    else {
        Add-Result PASS 'VBS' 'Virtualization-Based Security not running'
    }
}
catch {
    # Fallback: check registry
    try {
        $ci = (Get-ItemProperty 'HKLM:\SYSTEM\CurrentControlSet\Control\DeviceGuard\Scenarios\HypervisorEnforcedCodeIntegrity' -Name Enabled -ErrorAction Stop).Enabled
        if ($ci -eq 1) {
            Add-Result WARN 'VBS' 'Memory Integrity (HVCI) is enabled - can reduce VR performance' '7'
        }
        else {
            Add-Result PASS 'VBS' 'Memory Integrity is off'
        }
    }
    catch {
        Add-Result INFO 'VBS' 'Could not check VBS status'
    }
}

# --- 6d. Hyper-V ---
$hyperv = Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Hyper-V -ErrorAction SilentlyContinue
$vmPlatform = Get-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform -ErrorAction SilentlyContinue
$hvEnabled = ($hyperv -and $hyperv.State -eq 'Enabled') -or ($vmPlatform -and $vmPlatform.State -eq 'Enabled')
if ($hvEnabled) {
    Add-Result INFO 'Hyper-V' 'Hyper-V or Virtual Machine Platform is enabled (can add GPU scheduling overhead)'
}
else {
    Add-Result PASS 'Hyper-V' 'Not enabled'
}

# --- 7. Network profile (Air Link) ---
$netProfiles = @(Get-NetConnectionProfile -ErrorAction SilentlyContinue)
if ($netProfiles) {
    $public = $netProfiles | Where-Object { $_.NetworkCategory -eq 'Public' }
    if ($public) {
        Add-Result WARN 'Network' ('Public profile on ' + (($public | ForEach-Object InterfaceAlias) -join ', ') + ' - blocks Air Link discovery') '2'
    }
    else {
        Add-Result PASS 'Network' (($netProfiles | ForEach-Object { "$($_.Name)=$($_.NetworkCategory)" }) -join '; ')
    }
    $netDetail = @($netProfiles | ForEach-Object { "$($_.InterfaceAlias)  name=$($_.Name)  category=$($_.NetworkCategory)  ipv4=$($_.IPv4Connectivity)  ipv6=$($_.IPv6Connectivity)" })
    Add-Detail 'Network profiles' $netDetail
}
else {
    Add-Result INFO 'Network' 'No network profile info'
}

# Wi-Fi band info (5GHz vs 2.4GHz for Air Link)
$wifiAdapters = Get-NetAdapter -ErrorAction SilentlyContinue | Where-Object { $_.InterfaceDescription -match 'Wi-?Fi|Wireless|802\.11' -and $_.Status -eq 'Up' }
if ($wifiAdapters) {
    foreach ($wa in $wifiAdapters) {
        $wifiInfo = netsh wlan show interfaces 2>$null
        $channel = ($wifiInfo | Select-String 'Channel\s*:' | ForEach-Object { ($_ -split ':')[-1].Trim() }) | Select-Object -First 1
        $band = ($wifiInfo | Select-String 'Band\s*:' | ForEach-Object { ($_ -split ':')[-1].Trim() }) | Select-Object -First 1
        $speed = ($wifiInfo | Select-String 'Receive rate\s*\(Mbps\)\s*:' | ForEach-Object { ($_ -split ':')[-1].Trim() }) | Select-Object -First 1
        if ($band -and $band -match '2\.4') {
            Add-Result WARN 'Wi-Fi band' "Connected on 2.4 GHz (channel $channel) - Air Link requires 5 GHz" '2'
        }
        elseif ($band) {
            Add-Result INFO 'Wi-Fi band' "$band (channel $channel, ${speed} Mbps)"
        }
        if ($wifiInfo) { Add-Detail 'Wi-Fi interface' @($wifiInfo) }
    }
}

# --- 7b. Firewall rules for OVR ---
$fwRules = Get-NetFirewallRule -ErrorAction SilentlyContinue |
    Where-Object { $_.DisplayName -match 'OVR|Oculus|Meta.*Link' -and $_.Enabled -eq 'True' }
if ($fwRules) {
    $blocked = $fwRules | Where-Object { $_.Action -eq 'Block' }
    if ($blocked) {
        Add-Result WARN 'Firewall' ('Blocking rules found: ' + (($blocked | ForEach-Object DisplayName) -join '; ')) '2'
    }
    else {
        Add-Result PASS 'Firewall' "$(@($fwRules).Count) allow rule(s) for OVR/Oculus"
    }
    $fwDetail = @($fwRules | ForEach-Object { "$($_.Direction) $($_.Action) $($_.DisplayName) profile=$($_.Profile)" })
    Add-Detail 'Firewall rules (OVR)' $fwDetail
}
else {
    Add-Result INFO 'Firewall' 'No OVR/Oculus firewall rules found (Air Link may need inbound rules)'
}

# --- 8. USB selective suspend (check both AC and DC profiles) ---
try {
    $q = powercfg /query SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 2>$null
    $acLine = $q | Select-String 'Current AC Power Setting Index' | Select-Object -First 1
    $dcLine = $q | Select-String 'Current DC Power Setting Index' | Select-Object -First 1
    $acVal = if ($acLine) { (($acLine.ToString() -split ':')[-1]).Trim() } else { $null }
    $dcVal = if ($dcLine) { (($dcLine.ToString() -split ':')[-1]).Trim() } else { $null }
    if ($acVal -or $dcVal) {
        $problems = @()
        if ($acVal -and $acVal -ne '0x00000000') { $problems += "AC=$acVal" }
        if ($dcVal -and $dcVal -ne '0x00000000') { $problems += "DC=$dcVal" }
        if ($problems) {
            Add-Result WARN 'USB power' "USB selective suspend enabled ($($problems -join ', ')) - can cause random disconnects" '4'
        }
        else {
            Add-Result PASS 'USB power' 'USB selective suspend disabled (AC and DC)'
        }
    }
    else {
        Add-Result INFO 'USB power' 'Could not read selective-suspend setting'
    }
}
catch {
    Add-Result INFO 'USB power' 'powercfg query failed'
}

# --- 8b. Oculus Debug Tool overrides ---
$odtPath = "$env:ProgramFiles\Oculus\Support\oculus-diagnostics\OculusDebugTool.exe"
$odtCfg = "$env:LOCALAPPDATA\Oculus\OculusDebugToolSettings.json"
if (Test-Path $odtCfg) {
    $odtContent = Get-Content $odtCfg -Raw -ErrorAction SilentlyContinue
    if ($odtContent) {
        $odtNonDefault = @()
        if ($odtContent -match '"encodeBitrateMbps"\s*:\s*(\d+)' -and [int]$Matches[1] -ne 0) { $odtNonDefault += "bitrate=$($Matches[1])Mbps" }
        if ($odtContent -match '"encodeResolutionWidth"\s*:\s*(\d+)' -and [int]$Matches[1] -ne 0) { $odtNonDefault += "resWidth=$($Matches[1])" }
        if ($odtContent -match '"pixelsPerDisplayPixel"\s*:\s*([\d.]+)' -and [float]$Matches[1] -ne 0) { $odtNonDefault += "ppdp=$($Matches[1])" }
        if ($odtNonDefault) {
            Add-Result WARN 'ODT overrides' "Non-default ODT settings: $($odtNonDefault -join ', ') - reset to 0 if Link has issues" '7'
        }
        else {
            Add-Result PASS 'ODT overrides' 'All default (no custom encode settings)'
        }
        Add-Detail 'OculusDebugTool config' @($odtContent -split "`n")
    }
}
elseif (Test-Path $odtPath) {
    Add-Result INFO 'ODT overrides' 'ODT installed but no settings file (defaults in use)'
}

# --- 9. Streaming handshake + stuck USB discovery (single logcat pull) ---
if ($hasAdb -and $hasDevice) {
    if ($hasMetavr) {
        $log = (metavr log -n 500) 2>$null
    }
    else {
        $log = (adb logcat -d -t 500) 2>$null
    }
    if ($log | Select-String 'xrstreaming') {
        Add-Result PASS 'Streaming' 'xrstreaming activity seen in logcat'
    }
    else {
        Add-Result INFO 'Streaming' 'No xrstreaming in recent logcat (Link may be idle)'
    }
    if ($log | Select-String 'USB setup has been running') {
        Add-Result FAIL 'USB setup' 'USB discovery stuck - replug the cable and restart adb / OVRService' '3'
    }
    $streamLines = @($log | Select-String 'xrstreaming|PcLink|USB setup|LinkController|codec' |
            Select-Object -Last 30 | ForEach-Object { $_.ToString() })
    if ($streamLines) { Add-Detail 'Logcat (streaming)' $streamLines }
}

# --- 10. Unity OpenXR (editor log) ---
$ulog = Join-Path $env:LOCALAPPDATA 'Unity\Editor\Editor.log'
if (Test-Path $ulog) {
    $xr = @(Get-Content $ulog -Tail 400 -ErrorAction SilentlyContinue |
            Select-String 'OpenXR|xrCreateInstance|InitializeLoader' |
            Where-Object { $_ -notmatch 'Tests\.dll|Assembly' } |
            ForEach-Object { $_.ToString() })
    if ($xr | Where-Object { $_ -match 'xrCreateInstance' -and $_ -match 'oculus' }) {
        Add-Result PASS 'Unity OpenXR' 'xrCreateInstance with oculus runtime'
    }
    elseif ($xr) {
        Add-Result WARN 'Unity OpenXR' 'OpenXR referenced but no oculus xrCreateInstance - check runtime/loader' '6'
    }
    else {
        Add-Result INFO 'Unity OpenXR' 'No recent OpenXR init in Editor.log (Unity not in Play mode?)'
    }
    if ($xr) { Add-Detail 'Unity Editor.log (OpenXR)' ($xr | Select-Object -Last 20) }

    # Also grab any XR errors
    $xrErrors = @(Get-Content $ulog -Tail 400 -ErrorAction SilentlyContinue |
            Select-String 'XR_ERROR|OpenXR.*error|Failed.*OpenXR|xrCreateInstance.*failed' |
            ForEach-Object { $_.ToString() })
    if ($xrErrors) { Add-Detail 'Unity XR errors' $xrErrors }
}
else {
    Add-Result INFO 'Unity OpenXR' 'Unity Editor.log not found'
}

# --- 11. Meta app install ---
$paths = @("$env:ProgramFiles\Meta Horizon", "$env:ProgramFiles\Oculus", "${env:ProgramFiles(x86)}\Oculus")
$found = $paths | Where-Object { Test-Path $_ }
if ($found) {
    Add-Result PASS 'Meta app' ($found -join '; ')
}
else {
    Add-Result FAIL 'Meta app' 'Meta Horizon Link / Oculus install not found' '3'
}

# --- 12. System resources (RAM + disk) ---
$os = Get-CimInstance Win32_OperatingSystem -ErrorAction SilentlyContinue
if ($os) {
    $totalGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
    $freeGB = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
    $usedPct = [math]::Round((1 - $os.FreePhysicalMemory / $os.TotalVisibleMemorySize) * 100)
    if ($totalGB -lt 8) {
        Add-Result WARN 'RAM' "${totalGB}GB total (${freeGB}GB free, ${usedPct}% used) - 8GB+ recommended for Link" '7'
    }
    elseif ($usedPct -gt 90) {
        Add-Result WARN 'RAM' "${totalGB}GB total (${freeGB}GB free, ${usedPct}% used) - high memory pressure" '7'
    }
    else {
        Add-Result PASS 'RAM' "${totalGB}GB total (${freeGB}GB free, ${usedPct}% used)"
    }
}

# Disk space on the Oculus install drive
$installDrive = if ($found) { ($found[0])[0] + ':' } else { $env:SystemDrive }
$disk = Get-PSDrive $installDrive[0] -ErrorAction SilentlyContinue
if ($disk -and $disk.Free) {
    $freeGB = [math]::Round($disk.Free / 1GB, 1)
    if ($freeGB -lt 10) {
        Add-Result WARN 'Disk' "${freeGB}GB free on $installDrive - Link uses a streaming cache; low space can cause issues" '7'
    }
    else {
        Add-Result PASS 'Disk' "${freeGB}GB free on $installDrive"
    }
}

# --- 13. OVR runtime logs (recent errors) ---
$ovrLogDir = "$env:LOCALAPPDATA\Oculus"
if (Test-Path $ovrLogDir) {
    $recentLogs = Get-ChildItem $ovrLogDir -Filter '*.log' -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 3
    if ($recentLogs) {
        $errorLines = @()
        foreach ($lf in $recentLogs) {
            $tail = Get-Content $lf.FullName -Tail 200 -ErrorAction SilentlyContinue
            $errs = @($tail | Select-String 'ERROR|FATAL|CRASH|Exception|ovrError' |
                    Select-Object -Last 10 | ForEach-Object { "[$($lf.Name)] $_" })
            $errorLines += $errs
        }
        if ($errorLines) {
            Add-Result WARN 'OVR logs' "$(@($errorLines).Count) recent error(s) in Oculus runtime logs"
            Add-Detail 'OVR runtime log errors' ($errorLines | Select-Object -Last 30)
        }
        else {
            Add-Result PASS 'OVR logs' 'No recent errors in Oculus runtime logs'
        }
    }
}

# --- 14. QWAVE service (Quality Windows Audio Video Experience) ---
$qwave = Get-Service QWAVE -ErrorAction SilentlyContinue
if ($qwave) {
    if ($qwave.Status -ne 'Running') {
        Add-Result INFO 'QWAVE' "QoS service is $($qwave.Status) - starting it may improve Air Link streaming quality"
    }
}

# ===================================================================
# OUTPUT
# ===================================================================

if ($Json) {
    [pscustomobject]@{
        summary = $results
        detail  = $detail
    } | ConvertTo-Json -Depth 4
    return
}

$win = Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows NT\CurrentVersion' -ErrorAction SilentlyContinue
$cpuName = (Get-CimInstance Win32_Processor -ErrorAction SilentlyContinue | Select-Object -First 1).Name

Write-Output '=== Horizon Link Doctor ==='
Write-Output ('Host: {0}  Windows {1} (build {2}.{3})' -f $env:COMPUTERNAME, $win.DisplayVersion, $win.CurrentBuild, $win.UBR)
if ($cpuName) { Write-Output "CPU:  $cpuName" }
Write-Output ''

Write-Output '--- Summary ---'
foreach ($r in $results) {
    $line = '[{0,-4}] {1,-14} {2}' -f $r.Status, $r.Check, $r.Detail
    if ($r.Section) { $line += "  -> section $($r.Section)" }
    Write-Output $line
}
Write-Output ''
$sections = $results | Where-Object { $_.Section -and $_.Status -in 'FAIL', 'WARN' } |
    ForEach-Object Section | Select-Object -Unique | Sort-Object
if ($sections) {
    Write-Output ('Suggested triage section(s): ' + ($sections -join ', '))
}
else {
    Write-Output 'No problems detected by the doctor.'
}
$referencePath = Join-Path (Split-Path -Parent $PSScriptRoot) 'references\quest-link-troubleshooting.md'
Write-Output "Reference: $referencePath"
Write-Output ''

if ($detail.Count -gt 0) {
    Write-Output '--- Detail (for AI agent diagnosis) ---'
    foreach ($d in $detail) {
        Write-Output $d
    }
}
