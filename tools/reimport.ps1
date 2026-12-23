# Rebuilds the xob of the FBX files under a folder of this addon in a headless Workbench, then prints the result.
# -Names takes comma-separated asset folders or FBX stems. To build models and textures use -Ext fbx,png.
param(
    [string]$Root = "Assets/Vehicles/Planes/F16C", [int]$Minutes = 20, [string]$Ext = "fbx",
    [string]$Project, [string]$Names,
    [string]$AddonsDir = "D:\Program Files\Steam\steamapps\common\Arma Reforger\addons,$(Split-Path -Parent (Split-Path -Parent $PSScriptRoot))",
    [string]$Profile = "$env:USERPROFILE\Documents\My Games\ArmaReforgerWorkbench"
)
$ErrorActionPreference = "Stop"
$t = "D:\Program Files\Steam\steamapps\common\Arma Reforger Tools\Workbench"
if (!$Project) {
    if ($Root -match '^Assets[\\/]Vehicles[\\/]Planes[\\/]F16C([\\/]|$)') {
        $Project = Join-Path $PSScriptRoot "..\..\F-16C\addon.gproj"
    } else {
        $Project = Join-Path $PSScriptRoot "..\addon.gproj"
    }
}
$gproj = (Resolve-Path -LiteralPath $Project).Path
$projectId = [regex]::Match([IO.File]::ReadAllText($gproj), '(?m)^\s*ID\s+"([^"]+)"').Groups[1].Value
if (!$projectId) { throw "No project ID in $gproj" }
$logs = Join-Path $Profile "logs"
if (Get-Process ArmaReforgerWorkbenchSteamDiag -ErrorAction SilentlyContinue) { Write-Output "Workbench is already running; close it first."; exit 2 }
$dirAbs = Join-Path (Split-Path -Parent $gproj) $Root
$selected = $Names -split ","
$sourceFiles = foreach ($e in $Ext.Split(",")) {
    Get-ChildItem -LiteralPath $dirAbs -Recurse -File -Filter "*.$e" | Where-Object {
        -not $Names -or $_.Directory.Name -in $selected -or
        $_.Directory.Parent.Name -in $selected -or ($_.Extension -eq ".fbx" -and $_.BaseName -in $selected)
    }
}
if (-not $sourceFiles) { throw "No matching source files under $dirAbs" }
$before = @(Get-ChildItem -LiteralPath $logs -Directory -ErrorAction SilentlyContinue | Select-Object -ExpandProperty Name)
$a = @('-profile', ('"' + $Profile + '"'), '-gproj', ('"' + $gproj + '"'), '-addonsDir', ('"' + $AddonsDir + '"'), '-nosound', '-wbModule=ResourceManager', '-plugin=ISA_FC_ReimportPlugin', ('"-isaRoot=' + $Root + '"'), "-isaProject=$projectId", "-isaExt=$Ext")
if ($Names) { $a += "-isaNames=$Names" }
$outputs = foreach ($source in $sourceFiles) {
    $extension = if ($source.Extension -eq ".fbx") { ".xob" } else { ".edds" }
    @{ Source = $source; Path = [IO.Path]::ChangeExtension($source.FullName, $extension) }
}
$startedAt = [DateTime]::UtcNow
$p = Start-Process -WindowStyle Hidden "$t\ArmaReforgerWorkbenchSteamDiag.exe" -ArgumentList $a -WorkingDirectory $t -PassThru
$deadline = (Get-Date).AddMinutes($Minutes)
$stale = @($outputs).Count
$sl = $null
while ((Get-Date) -lt $deadline -and -not $p.HasExited) {
    Start-Sleep 2
    if (!$sl) {
        $dir = Get-ChildItem -LiteralPath $logs -Directory -ErrorAction SilentlyContinue | Where-Object { $before -notcontains $_.Name } | Sort-Object LastWriteTime -Descending | Select-Object -First 1
        if ($dir) {
            $candidate = Join-Path $dir.FullName "console.log"
            if (Test-Path -LiteralPath $candidate) { $sl = $candidate }
        }
    }
    if ($sl -and (Select-String -LiteralPath $sl -Pattern "Can't compile|Could not initialize platform services" -Quiet)) { break }
    $stale = @($outputs | Where-Object {
        $output = Get-Item -LiteralPath $_.Path -ErrorAction SilentlyContinue
        !$output -or $output.LastWriteTimeUtc -lt $startedAt -or $output.LastWriteTimeUtc -lt $_.Source.LastWriteTimeUtc
    }).Count
    if ($stale -eq 0) { Start-Sleep 10; break }
}
if (-not $p.HasExited) { Stop-Process $p -Force -ErrorAction SilentlyContinue }
Write-Output "STALE_XOB=$stale"
if (!$sl) { throw "Workbench did not write a log under $logs (exit $($p.ExitCode))" }
Write-Output "EXIT=$($p.ExitCode) LOG=$sl"
Select-String -LiteralPath $sl -Pattern "ISA_FC_REIMPORT|Build successful|SCRIPT +\(E\)|Can't compile|\(E\)" | Select-Object -First 60 | ForEach-Object { $_.Line.Substring(0, [Math]::Min(300, $_.Line.Length)) }
if ($stale -ne 0) { exit 1 }
