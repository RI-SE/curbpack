# SYS-05: run on the Windows packaging runner. Downloads and PATH changes stay in fixtures.
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot/../scripts/install/windows.ps1"
$originalSetInstallPath = (Get-Command Set-InstallPath).ScriptBlock

$root = Join-Path ([IO.Path]::GetTempPath()) ('curbpack-install-test-' + [Guid]::NewGuid())
$fixture = Join-Path $root 'release'
$destination = Join-Path $root 'installed programs'
$homeDir = Join-Path $root 'home'
$env:CURBPACK_VERSION = 'fixture-release'
$env:CURBPACK_INSTALL_DIR = $destination
$env:USERPROFILE = $homeDir
$script:pathAdded = $null
$script:publishedAt = '2026-12-18T12:00:00Z'
$script:failCurbcheckMove = $false
$script:lockUserDirAfterProgramMove = $false
$script:userDirDeny = $null
$script:hostOutput = @()

function Write-Host {
    param([Parameter(ValueFromRemainingArguments = $true)]$Message)
    $script:hostOutput += (($Message | ForEach-Object { "$_" }) -join ' ')
}
function Move-Item {
    param(
        [Parameter(Mandatory = $true)][string]$LiteralPath,
        [Parameter(Mandatory = $true)][string]$Destination,
        [switch]$Force
    )
    if ($script:failCurbcheckMove -and $Destination.EndsWith('curbcheck.exe')) {
        throw 'move failed for curbcheck'
    }
    Microsoft.PowerShell.Management\Move-Item -LiteralPath $LiteralPath -Destination $Destination -Force:$Force
    if ($script:lockUserDirAfterProgramMove -and ($Destination.EndsWith('curbpack-studio.exe') -or $Destination.EndsWith('curbcheck.exe'))) {
        $lockedFile = User-StudioFile
        $lockedDir = Split-Path $lockedFile
        if ($env:OS -eq 'Windows_NT' -and (Get-Command Get-Acl -ErrorAction SilentlyContinue)) {
            (Get-Item -LiteralPath $lockedFile).IsReadOnly = $true
            $acl = Get-Acl -LiteralPath $lockedDir
            $deny = New-Object System.Security.AccessControl.FileSystemAccessRule(
                [System.Security.Principal.WindowsIdentity]::GetCurrent().Name,
                'Write,DeleteSubdirectoriesAndFiles',
                'ContainerInherit,ObjectInherit',
                'None',
                'Deny')
            $acl.AddAccessRule($deny)
            Set-Acl -LiteralPath $lockedDir -AclObject $acl
            $script:userDirDeny = $deny
        }
        else {
            chmod 444 $lockedFile
            chmod 555 $lockedDir
        }
    }
}
function Set-InstallPath([string]$Directory) { $script:pathAdded = $Directory }
function Invoke-WebRequest([string]$Uri, [string]$OutFile, [switch]$UseBasicParsing) {
    $script:downloads += $Uri
    Copy-Item -LiteralPath (Join-Path $fixture ($Uri.Split('/')[-1])) -Destination $OutFile
}
function Invoke-RestMethod([string]$Uri) {
    $script:downloads += $Uri
    if ($Uri -like '*/releases/tags/*') {
        if ($script:publishedAt -eq 'missing') { return @{ tag_name = 'fixture-release' } }
        return @{ tag_name = 'fixture-release'; published_at = $script:publishedAt }
    }
    return @{ tag_name = 'fixture-release' }
}
function User-StudioFile { Join-Path $homeDir '.curbpack\curbpack-studio.json' }
function Write-UserStudio([string]$Json) {
    $path = User-StudioFile
    New-Item -ItemType Directory -Force -Path (Split-Path $path) | Out-Null
    [IO.File]::WriteAllText($path, $Json)
}
function Read-UserStudio { Get-Content -Raw -LiteralPath (User-StudioFile) | ConvertFrom-Json }
function Assert-Equal($Actual, $Expected) {
    if ($Actual -cne $Expected) { throw "Expected '$Expected', got '$Actual'" }
}
function Reset-Fixture {
    $env:CURBPACK_VERSION = 'fixture-release'
    $env:CURBPACK_INSTALL_DIR = $destination
    $env:USERPROFILE = $homeDir
    $script:publishedAt = '2026-12-18T12:00:00Z'
    New-Item -ItemType Directory -Force -Path $fixture, $destination, $homeDir | Out-Null
    $userDir = Join-Path $homeDir '.curbpack'
    if (Test-Path -LiteralPath $userDir) { Remove-Item -Recurse -Force -LiteralPath $userDir }
    $sums = @()
    foreach ($name in @('curbpack-studio', 'curbcheck')) {
        $asset = "$name-windows-x64.exe"
        [IO.File]::WriteAllText((Join-Path $fixture $asset), "new $name")
        [IO.File]::WriteAllText((Join-Path $destination "$name.exe"), "old $name")
        $hash = (Get-FileHash -LiteralPath (Join-Path $fixture $asset) -Algorithm SHA256).Hash
        $sums += "$hash  $asset"
    }
    $sums | Set-Content -LiteralPath (Join-Path $fixture 'SHA256SUMS') -Encoding ascii
    $script:pathAdded = $null
    $script:downloads = @()
    $script:failCurbcheckMove = $false
    $script:lockUserDirAfterProgramMove = $false
    $script:userDirDeny = $null
    $script:hostOutput = @()
}
function Assert-InstallFails {
    $failed = $false
    try { Install-Programs @('curbpack-studio', 'curbcheck') }
    catch { $failed = $true }
    if (-not $failed) { throw 'Expected installation to fail' }
    foreach ($name in @('curbpack-studio', 'curbcheck')) {
        Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination "$name.exe")) "old $name"
    }
    Assert-Equal $script:pathAdded $null
}

try {
    Reset-Fixture
    Install-Programs @('curbpack-studio', 'curbcheck')
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbpack-studio.exe')) 'new curbpack-studio'
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbcheck.exe')) 'new curbcheck'
    Assert-Equal $script:pathAdded $destination
    foreach ($url in $script:downloads) {
        $asset = $url.Contains('/releases/download/fixture-release/')
        $tag = $url.EndsWith('/releases/tags/fixture-release')
        if (-not ($asset -or $tag)) { throw "Unexpected release URL: $url" }
    }
    if (-not ($script:downloads | Where-Object { $_.EndsWith('/releases/tags/fixture-release') })) {
        throw 'Expected a fixture request for the release published_at'
    }
    $installed = Read-UserStudio
    Assert-Equal $installed.format_version 1
    Assert-Equal $installed.installation.tag 'fixture-release'
    Assert-Equal $installed.installation.published_at '2026-12-18T12:00:00Z'
    Assert-Equal $installed.installation.directory $destination
    Assert-Equal (@($installed.installation.programs) -join ',') 'curbpack-studio,curbcheck'
    Assert-Equal $installed.releases.check_for_updates $true
    Assert-Equal $installed.releases.include_prerelease $true
    Assert-Equal $installed.bind.host '127.0.0.1'
    Assert-Equal $installed.bind.port 8770
    Assert-Equal $installed.model.name 'qwen3-coder:30b'
    Assert-Equal $installed.paths.extract_work_dir '.curbpack/extract'
    Assert-Equal $installed.researcher_mode $false
    if (Test-Path -LiteralPath (Join-Path $destination 'curbpack-install.txt')) { throw 'curbpack-install.txt was written' }

    Reset-Fixture
    Install-Programs @('curbcheck')
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbpack-studio.exe')) 'old curbpack-studio'
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbcheck.exe')) 'new curbcheck'

    Reset-Fixture
    [IO.File]::WriteAllText((Join-Path $fixture 'curbcheck-windows-x64.exe'), 'tampered')
    Assert-InstallFails

    Reset-Fixture
    Remove-Item -LiteralPath (Join-Path $fixture 'curbcheck-windows-x64.exe')
    Assert-InstallFails

    Reset-Fixture
    Set-Content -LiteralPath (Join-Path $fixture 'SHA256SUMS') -Value ''
    Assert-InstallFails

    Reset-Fixture
    $env:CURBPACK_VERSION = 'latest'
    Install-Programs @('curbcheck')
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbcheck.exe')) 'new curbcheck'

    Reset-Fixture
    Install-Programs @('curbpack-studio', 'curbcheck')
    Install-Programs @('curbpack-studio', 'curbcheck')
    Assert-Equal @(Get-ChildItem -LiteralPath $destination).Count 2

    Reset-Fixture
    $env:CURBPACK_VERSION = '../invalid'
    Assert-InstallFails
    Assert-Equal $script:downloads.Count 0

    Reset-Fixture
    $env:CURBPACK_INSTALL_DIR = $null
    $env:LOCALAPPDATA = Join-Path $root 'default user'
    Install-Programs @('curbcheck')
    $defaultDirectory = Join-Path $env:LOCALAPPDATA 'Programs\Curbpack'
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $defaultDirectory 'curbcheck.exe')) 'new curbcheck'
    Assert-Equal $script:pathAdded $defaultDirectory

    Reset-Fixture
    Write-UserStudio @'
{
  "bind": {"host": "10.0.0.8", "port": 9001},
  "model": {"endpoint": "http://127.0.0.1:11434", "api_key": "", "name": "kept-model", "temperature": 0.2},
  "prompts": {"interpret": null, "discovery_hints": null},
  "paths": {"temp_dir": ".curbpack/tmp", "extract_work_dir": "user-extract", "keys_file": null},
  "researcher_mode": true,
  "releases": {"check_for_updates": false, "include_prerelease": false}
}
'@
    Install-Programs @('curbpack-studio', 'curbcheck')
    $kept = Read-UserStudio
    Assert-Equal $kept.format_version 1
    Assert-Equal $kept.bind.host '10.0.0.8'
    Assert-Equal $kept.bind.port 9001
    Assert-Equal $kept.model.name 'kept-model'
    Assert-Equal $kept.model.endpoint 'http://127.0.0.1:11434'
    Assert-Equal $kept.prompts.interpret $null
    Assert-Equal $kept.paths.temp_dir '.curbpack/tmp'
    Assert-Equal $kept.paths.extract_work_dir 'user-extract'
    Assert-Equal $kept.paths.keys_file $null
    Assert-Equal $kept.researcher_mode $true
    Assert-Equal $kept.releases.check_for_updates $false
    Assert-Equal $kept.releases.include_prerelease $false
    Assert-Equal $kept.installation.tag 'fixture-release'
    Assert-Equal $kept.installation.published_at '2026-12-18T12:00:00Z'
    Assert-Equal $kept.installation.directory $destination
    Assert-Equal (@($kept.installation.programs) -join ',') 'curbpack-studio,curbcheck'
    if (Test-Path -LiteralPath (Join-Path $destination 'curbpack-install.txt')) { throw 'curbpack-install.txt was written' }

    Reset-Fixture
    Install-Programs @('curbcheck')
    $checker = Read-UserStudio
    Assert-Equal $checker.format_version 1
    Assert-Equal $checker.installation.tag 'fixture-release'
    Assert-Equal $checker.installation.published_at '2026-12-18T12:00:00Z'
    Assert-Equal $checker.installation.directory $destination
    Assert-Equal (@($checker.installation.programs) -join ',') 'curbcheck'

    Reset-Fixture
    Write-UserStudio @'
{
  "bind": {"host": "10.0.0.8", "port": 9001},
  "model": {"endpoint": "http://127.0.0.1:11434", "api_key": "", "name": "kept-model", "temperature": 0.2},
  "prompts": {"interpret": null, "discovery_hints": null},
  "paths": {"temp_dir": ".curbpack/tmp", "extract_work_dir": "user-extract", "keys_file": null},
  "researcher_mode": true,
  "format_version": 1,
  "installation": {"tag": "previous-release", "published_at": "2026-12-01T00:00:00Z", "directory": "D", "programs": ["curbpack-studio", "curbcheck"]},
  "releases": {"check_for_updates": false, "include_prerelease": false}
}
'@
    [IO.File]::WriteAllText((Join-Path $fixture 'curbcheck-windows-x64.exe'), 'tampered')
    Assert-InstallFails
    $failed = Read-UserStudio
    Assert-Equal $failed.installation.tag 'previous-release'
    Assert-Equal $failed.installation.published_at '2026-12-01T00:00:00Z'

    Reset-Fixture
    Write-UserStudio @'
{
  "bind": {"host": "10.0.0.8", "port": 9001},
  "model": {"endpoint": "http://127.0.0.1:11434", "api_key": "", "name": "kept-model", "temperature": 0.2},
  "prompts": {"interpret": null, "discovery_hints": null},
  "paths": {"temp_dir": ".curbpack/tmp", "extract_work_dir": "user-extract", "keys_file": null},
  "researcher_mode": true,
  "format_version": 1,
  "installation": {"tag": "previous-release", "published_at": "2026-12-01T00:00:00Z", "directory": "D", "programs": ["curbpack-studio", "curbcheck"]},
  "releases": {"check_for_updates": false, "include_prerelease": false}
}
'@
    $userFile = User-StudioFile
    $userDir = Split-Path $userFile
    try {
        $script:lockUserDirAfterProgramMove = $true
        $saveFailed = $false
        try { Install-Programs @('curbpack-studio', 'curbcheck') } catch { $saveFailed = $true }
        if (-not $saveFailed) { throw 'Expected installation to fail when the user file cannot be saved' }
        if ($script:hostOutput -match 'Installation complete') { throw 'Installer reported success after the user file could not be saved' }
        Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbpack-studio.exe')) 'new curbpack-studio'
        Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbcheck.exe')) 'new curbcheck'
        $after = Read-UserStudio
        Assert-Equal $after.installation.tag 'previous-release'
        Assert-Equal $after.installation.published_at '2026-12-01T00:00:00Z'
    }
    finally {
        if ($env:OS -eq 'Windows_NT' -and (Get-Command Get-Acl -ErrorAction SilentlyContinue)) {
            if ($script:userDirDeny) {
                $acl = Get-Acl -LiteralPath $userDir
                $acl.RemoveAccessRule($script:userDirDeny) | Out-Null
                Set-Acl -LiteralPath $userDir -AclObject $acl
            }
            if (Test-Path -LiteralPath $userFile -PathType Leaf) {
                (Get-Item -LiteralPath $userFile).IsReadOnly = $false
            }
        }
        else {
            chmod 755 $userDir
            if (Test-Path -LiteralPath $userFile -PathType Leaf) { chmod 644 $userFile }
        }
    }

    Reset-Fixture
    Write-UserStudio @'
{
  "bind": {"host": "10.0.0.8", "port": 9001},
  "model": {"endpoint": "http://127.0.0.1:11434", "api_key": "", "name": "kept-model", "temperature": 0.2},
  "prompts": {"interpret": null, "discovery_hints": null},
  "paths": {"temp_dir": ".curbpack/tmp", "extract_work_dir": "user-extract", "keys_file": null},
  "researcher_mode": true,
  "format_version": 1,
  "installation": {"tag": "previous-release", "published_at": "2026-12-01T00:00:00Z", "directory": "D", "programs": ["curbpack-studio", "curbcheck"]},
  "releases": {"check_for_updates": false, "include_prerelease": false}
}
'@
    $script:failCurbcheckMove = $true
    $partialFailed = $false
    try { Install-Programs @('curbpack-studio', 'curbcheck') } catch { $partialFailed = $true }
    if (-not $partialFailed) { throw 'Expected installation to fail after one program was replaced' }
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbpack-studio.exe')) 'new curbpack-studio'
    $partial = Read-UserStudio
    Assert-Equal $partial.installation.tag 'previous-release'
    Assert-Equal $partial.installation.published_at '2026-12-01T00:00:00Z'

    Reset-Fixture
    $script:publishedAt = 'missing'
    $missingPublished = $false
    try { Install-Programs @('curbpack-studio', 'curbcheck') } catch { $missingPublished = $true }
    if (-not $missingPublished) { throw 'Expected installation to fail when published_at is missing' }
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbpack-studio.exe')) 'old curbpack-studio'
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbcheck.exe')) 'old curbcheck'
    if (Test-Path -LiteralPath (User-StudioFile)) { throw 'Missing published_at wrote a user installation file' }

    Reset-Fixture
    $script:publishedAt = 'not-a-time'
    $invalidPublished = $false
    try { Install-Programs @('curbpack-studio', 'curbcheck') } catch { $invalidPublished = $true }
    if (-not $invalidPublished) { throw 'Expected installation to fail when published_at is invalid' }
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbpack-studio.exe')) 'old curbpack-studio'
    Assert-Equal (Get-Content -Raw -LiteralPath (Join-Path $destination 'curbcheck.exe')) 'old curbcheck'
    if (Test-Path -LiteralPath (User-StudioFile)) { throw 'Invalid published_at wrote a user installation file' }

    Microsoft.PowerShell.Utility\Write-Host 'PowerShell installers: 16 scenarios passed (fixture downloads and PATH callback; native Windows PATH persistence is a separate acceptance check).'

    if ([Environment]::OSVersion.Platform -eq [PlatformID]::Win32NT) {
        $originalUserPath = [Environment]::GetEnvironmentVariable('Path', 'User')
        $originalProcessPath = $env:Path
        try {
            & $originalSetInstallPath $destination
            & $originalSetInstallPath $destination
            $entries = @([Environment]::GetEnvironmentVariable('Path', 'User') -split ';')
            Assert-Equal @($entries | Where-Object { $_ -eq $destination }).Count 1
            if (@($env:Path -split ';') -notcontains $destination) { throw 'Process PATH was not updated' }
            Write-Host 'Native Windows user PATH persistence and idempotence: passed.'
        }
        finally {
            [Environment]::SetEnvironmentVariable('Path', $originalUserPath, 'User')
            $env:Path = $originalProcessPath
        }
    }
    else {
        Write-Host 'Native Windows user PATH persistence: NOT RUN (this runtime is not Windows).'
    }
}
finally {
    Remove-Item -Recurse -Force -LiteralPath $root
}
