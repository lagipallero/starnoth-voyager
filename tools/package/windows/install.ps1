# Install (or remove) the Starnoth add-on for Battle for Wesnoth (Windows).
#
#   install.ps1                     install / update the add-on and the starmap route line
#   install.ps1 -NoOverrides        install the add-on only (keep Wesnoth's footprints)
#   install.ps1 -RemoveOverrides    put Wesnoth's own footprint images back
#   install.ps1 -Uninstall          remove the add-on and the route line
#   install.ps1 [options] PATH      use this Wesnoth user-data folder instead of finding it
#
# "Install Starnoth.bat" runs this with -Interactive: it then asks before changing anything outside the
# add-on, starts Wesnoth once if it has never been run, and offers to open the game at the end.
# Windows counterpart of install.sh; keep the two in step. Written for Windows PowerShell 5.1 (ASCII only).
param(
    [switch]$Interactive,
    [switch]$Uninstall,
    [switch]$NoOverrides,
    [switch]$RemoveOverrides,
    [Parameter(Position = 0)][string]$UserData = ""
)
$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$SteamAppId = 599390

function Ask([string]$Question, [string]$Default) {
    if (-not $Interactive) { return ($Default -eq 'y') }
    if ($Default -eq 'y') { $suffix = '[Y/n]' } else { $suffix = '[y/N]' }
    $answer = Read-Host "$Question $suffix"
    if ($answer -match '^[Yy]') { return $true }
    if ($answer -match '^[Nn]') { return $false }
    return ($Default -eq 'y')
}

function Find-UserData {
    # Wesnoth keeps its user data in Documents\My Games\Wesnoth<version> (Steam and wesnoth.org builds alike).
    # GetFolderPath follows Documents when OneDrive or the user has moved it.
    $docs = @([Environment]::GetFolderPath('MyDocuments'))
    if ($env:USERPROFILE) { $docs += (Join-Path $env:USERPROFILE 'Documents') }
    $docs = $docs | Where-Object { $_ } | Select-Object -Unique
    $found = ''
    foreach ($version in '1.18', '1.20') {
        foreach ($d in $docs) {
            $dir = Join-Path $d "My Games\Wesnoth$version"
            if (Test-Path -LiteralPath $dir -PathType Container) { $found = $dir; break }
        }
    }
    return $found
}

function Get-SteamLibraries {
    $roots = @()
    try {
        $sp = (Get-ItemProperty -Path 'HKCU:\Software\Valve\Steam' -Name SteamPath -ErrorAction Stop).SteamPath
        if ($sp) { $roots += ($sp -replace '/', '\') }
    } catch { }
    if (${env:ProgramFiles(x86)}) { $roots += (Join-Path ${env:ProgramFiles(x86)} 'Steam') }
    if ($env:ProgramFiles) { $roots += (Join-Path $env:ProgramFiles 'Steam') }
    $libs = @()
    foreach ($r in $roots) {
        $libs += $r
        $vdf = Join-Path $r 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf -PathType Leaf) {
            $text = Get-Content -LiteralPath $vdf -Raw
            foreach ($m in [regex]::Matches($text, '"path"\s+"([^"]+)"')) { $libs += ($m.Groups[1].Value -replace '\\\\', '\') }
        }
    }
    return $libs | Select-Object -Unique
}

function Find-App {
    $paths = @()
    foreach ($lib in Get-SteamLibraries) { $paths += (Join-Path $lib 'steamapps\common\wesnoth\wesnoth.exe') }
    $dirs = @($env:ProgramFiles, ${env:ProgramFiles(x86)})
    if ($env:LOCALAPPDATA) { $dirs += (Join-Path $env:LOCALAPPDATA 'Programs') }
    foreach ($pf in $dirs) {
        if ($pf -and (Test-Path -LiteralPath $pf -PathType Container)) {
            Get-ChildItem -LiteralPath $pf -Directory -Filter '*Wesnoth*' -ErrorAction SilentlyContinue |
                Sort-Object Name -Descending | ForEach-Object { $paths += (Join-Path $_.FullName 'wesnoth.exe') }
        }
    }
    foreach ($p in $paths) { if (Test-Path -LiteralPath $p -PathType Leaf) { return $p } }
    return ''
}

function Start-Wesnoth([string]$App) {
    # A Steam copy is started through Steam so that it gets its overlay and cloud saves.
    if ($App -match '\\steamapps\\common\\') { Start-Process "steam://rungameid/$SteamAppId" }
    else { Start-Process -FilePath $App -WorkingDirectory (Split-Path -Parent $App) }
}

function Test-WesnothRunning {
    return [bool](Get-Process -Name 'wesnoth' -ErrorAction SilentlyContinue)
}

function Get-Tree([string]$Root) {
    # Relative path and size of every file, to check that a copy is complete.
    $Root = (Resolve-Path -LiteralPath $Root).ProviderPath.TrimEnd('\')
    $items = Get-ChildItem -LiteralPath $Root -Recurse -File -Force |
        Where-Object { $_.Name -ne '.DS_Store' } |
        ForEach-Object { $_.FullName.Substring($Root.Length) + '|' + $_.Length } | Sort-Object
    return ($items -join "`n")
}

if (-not $UserData) { $UserData = Find-UserData }

if (-not $UserData) {
    $app = Find-App
    if ($Interactive -and $app) {
        Write-Host "Wesnoth has not been started yet, so its folders do not exist."
        Write-Host "Starting Wesnoth once now... (you can quit it again once it shows the main menu)"
        Start-Wesnoth $app
        for ($i = 0; $i -lt 180 -and -not (Find-UserData); $i++) { Start-Sleep -Seconds 1 }
        $UserData = Find-UserData
    }
}
if (-not $UserData) {
    Write-Host ""
    Write-Host "Could not find Wesnoth's user data folder."
    if (-not (Find-App)) {
        Write-Host "Is Battle for Wesnoth installed? Get it from Steam or https://www.wesnoth.org, start it once, then run this again."
    } else {
        Write-Host "Start Wesnoth once (until the main menu appears), then run this again."
    }
    Write-Host "Or pass the folder shown in Wesnoth's Game Version dialog (Paths -> User Data):"
    Write-Host "  powershell -ExecutionPolicy Bypass -File install.ps1 `"$env:USERPROFILE\Documents\My Games\Wesnoth1.18`""
    exit 1
}
$Target = Join-Path $UserData 'data\add-ons\Starnoth'
$Footsteps = Join-Path $Here 'userdata-overrides\images\footsteps'

function Remove-Overrides {
    if (Test-Path -LiteralPath $Footsteps -PathType Container) {
        foreach ($f in Get-ChildItem -LiteralPath $Footsteps -Filter '*.png') {
            $dest = Join-Path $UserData "images\footsteps\$($f.Name)"
            if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Force }
        }
        Write-Host "Removed the starmap route line; Wesnoth's footprints are back."
    }
}

if ($Uninstall) {
    if (Test-Path -LiteralPath $Target) { Remove-Item -LiteralPath $Target -Recurse -Force }
    Write-Host "Removed the Starnoth add-on from $Target"
    Remove-Overrides
    Write-Host "Done. Restart Wesnoth if it is open."
    exit 0
}
if ($RemoveOverrides) {
    Remove-Overrides
    exit 0
}

if (Test-WesnothRunning) {
    Write-Host "Note: Wesnoth is open. The install works anyway, but restart Wesnoth afterwards to load the add-on."
}

$Source = Join-Path $Here 'Starnoth'
if (-not (Test-Path -LiteralPath (Join-Path $Source '_main.cfg') -PathType Leaf)) {
    Write-Host "The Starnoth folder is missing next to this installer. Unzip the whole download first, then run it again."
    exit 1
}
New-Item -ItemType Directory -Force -Path (Join-Path $UserData 'data\add-ons') | Out-Null
# Copy, then compare: antivirus scanners and a running Wesnoth can lock files mid-copy, so retry a few times.
$want = Get-Tree $Source
$ok = $false
for ($attempt = 1; $attempt -le 5 -and -not $ok; $attempt++) {
    try {
        if (Test-Path -LiteralPath $Target) { Remove-Item -LiteralPath $Target -Recurse -Force }
        Copy-Item -LiteralPath $Source -Destination $Target -Recurse -Force
        $ok = ((Get-Tree $Target) -eq $want)
    } catch {
        $ok = $false
    }
    if (-not $ok) {
        Write-Host "Copy interrupted, retrying ($attempt)..."
        Start-Sleep -Seconds 1
    }
}
if (-not $ok) {
    Write-Host "Install failed: the copy does not match. Quit Wesnoth and run the installer again."
    exit 1
}
Write-Host "Installed Starnoth into $Target"

# The starmap route line replaces Wesnoth's footprint images, which an add-on cannot do itself, so it applies
# to every Wesnoth game while installed.
if (-not $NoOverrides -and (Test-Path -LiteralPath $Footsteps -PathType Container)) {
    if ($Interactive) {
        Write-Host ""
        Write-Host "Starnoth can also draw planned moves as a glowing blue starmap course instead of footprints."
        Write-Host "This changes the footprints in ALL Wesnoth games (Uninstall Starnoth.bat puts them back)."
    }
    if (Ask "Install the starmap route line?" 'y') {
        $dest = Join-Path $UserData 'images\footsteps'
        New-Item -ItemType Directory -Force -Path $dest | Out-Null
        Copy-Item -Path (Join-Path $Footsteps '*.png') -Destination $dest -Force
        Write-Host "Installed starmap route images into $dest (all Wesnoth games)"
    }
}

if ($Interactive) {
    Write-Host ""
    Write-Host "All done! In Wesnoth: Multiplayer -> Local Game, choose the Starnoth era, then a Starnoth map."
    $app = Find-App
    if (Test-WesnothRunning) {
        Write-Host "Wesnoth is open: quit and restart it to load Starnoth."
    } elseif ($app -and (Ask "Open Wesnoth now?" 'y')) {
        Start-Wesnoth $app
    }
}
