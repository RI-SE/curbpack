# Shared implementation; package_installers.py adds the fixed program selection.
$ErrorActionPreference = 'Stop'

function Set-InstallPath([string]$Directory) {
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    if (@($userPath -split ';') -notcontains $Directory) {
        [Environment]::SetEnvironmentVariable('Path', "$Directory;$userPath", 'User')
    }
    if (@($env:Path -split ';') -notcontains $Directory) {
        $env:Path = "$Directory;$env:Path"
    }
}

function Test-PublishedAt([string]$Value) {
    return $Value -match '^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?(Z|[+-]\d{2}:\d{2})$'
}

function Get-CreatedUserStudio {
    return [ordered]@{
        bind = [ordered]@{ host = '127.0.0.1'; port = 8770 }
        model = [ordered]@{
            endpoint = 'http://127.0.0.1:11434'
            api_key = ''
            name = 'qwen3-coder:30b'
            temperature = 0.2
        }
        prompts = [ordered]@{ interpret = $null; discovery_hints = $null }
        paths = [ordered]@{
            temp_dir = '.curbpack/tmp'
            extract_work_dir = '.curbpack/extract'
            keys_file = $null
        }
        researcher_mode = $false
        releases = [ordered]@{
            check_for_updates = $true
            include_prerelease = $true
        }
    }
}

function Write-UserInstallation([string]$Tag, [string]$PublishedAt, [string]$Directory, [string[]]$Programs, [string]$Status = 'OK', [switch]$KeepIdentity) {
    if (-not $env:USERPROFILE) { throw 'USERPROFILE is not set.' }
    $userDir = Join-Path $env:USERPROFILE '.curbpack'
    $userFile = Join-Path $userDir 'curbpack-studio.json'
    $existingInstallation = $null
    $rawUserFile = $null
    if (Test-Path -LiteralPath $userFile -PathType Leaf) {
        $utf8 = New-Object System.Text.UTF8Encoding $false
        $rawUserFile = [IO.File]::ReadAllText($userFile, $utf8)
        $document = $rawUserFile | ConvertFrom-Json
        $existingInstallation = $document.installation
    }
    else {
        $document = [pscustomobject](Get-CreatedUserStudio)
    }
    if ($KeepIdentity -and $existingInstallation) {
        $Tag = [string]$existingInstallation.tag
        if ($rawUserFile -match '"installation"\s*:\s*\{(?<block>[\s\S]*?)\}' -and $Matches['block'] -match '"published_at"\s*:\s*"(?<published>[^"]+)"') {
            $PublishedAt = $Matches['published']
        }
        else {
            $keptPublished = $existingInstallation.published_at
            if ($keptPublished -is [datetime]) {
                $PublishedAt = $keptPublished.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
            }
            else {
                $PublishedAt = [string]$keptPublished
            }
        }
        $Directory = [string]$existingInstallation.directory
        $Programs = @($existingInstallation.programs)
    }
    $installation = [pscustomobject]@{
        tag = $Tag
        published_at = $PublishedAt
        directory = $Directory
        programs = @($Programs)
        status = $Status
    }
    $document | Add-Member -NotePropertyName format_version -NotePropertyValue 1 -Force
    $document | Add-Member -NotePropertyName installation -NotePropertyValue $installation -Force
    if (-not (Test-Path -LiteralPath $userDir)) {
        New-Item -ItemType Directory -Path $userDir | Out-Null
    }
    $temporary = Join-Path $userDir ('.curbpack-studio.json.' + [Guid]::NewGuid() + '.tmp')
    try {
        $json = $document | ConvertTo-Json -Depth 8
        if (@($Programs).Count -eq 1) {
            $escaped = [regex]::Escape($Programs[0])
            $json = [regex]::Replace($json, '"programs"\s*:\s*"' + $escaped + '"', '"programs": ["' + $Programs[0] + '"]')
        }
        $utf8 = New-Object System.Text.UTF8Encoding $false
        [IO.File]::WriteAllText($temporary, $json + [Environment]::NewLine, $utf8)
        Move-Item -Force -LiteralPath $temporary -Destination $userFile
    }
    catch {
        if (Test-Path -LiteralPath $temporary) { Remove-Item -Force -LiteralPath $temporary }
        throw
    }
}

function Install-Programs([string[]]$Programs) {
    $architecture = $env:PROCESSOR_ARCHITEW6432
    if (-not $architecture) { $architecture = $env:PROCESSOR_ARCHITECTURE }
    if ($env:OS -ne 'Windows_NT' -or $architecture -ne 'AMD64') {
        throw 'This installer requires Windows x64.'
    }
    $version = $env:CURBPACK_VERSION
    if (-not $version -or $version -eq 'latest') {
        $version = (Invoke-RestMethod -Uri 'https://api.github.com/repos/RI-SE/curbpack/releases/latest').tag_name
    }
    if (-not $version -or $version -notmatch '^[a-zA-Z0-9._-]+$') { throw 'Invalid release tag.' }
    $installDir = $env:CURBPACK_INSTALL_DIR
    if (-not $installDir) { $installDir = Join-Path $env:LOCALAPPDATA 'Programs\Curbpack' }
    $base = "https://github.com/RI-SE/curbpack/releases/download/$version"
    $temporary = Join-Path ([IO.Path]::GetTempPath()) ('curbpack-install-' + [Guid]::NewGuid())
    $staging = $null
    New-Item -ItemType Directory -Path $temporary | Out-Null
    try {
        Write-Host "Installing release $version for Windows x64"
        $sumsPath = Join-Path $temporary 'SHA256SUMS'
        Invoke-WebRequest -UseBasicParsing -Uri "$base/SHA256SUMS" -OutFile $sumsPath
        $sums = Get-Content -LiteralPath $sumsPath
        foreach ($program in $Programs) {
            $asset = "$program-windows-x64.exe"
            $download = Join-Path $temporary $asset
            Invoke-WebRequest -UseBasicParsing -Uri "$base/$asset" -OutFile $download
            $entries = @($sums | Where-Object { $_ -cmatch ('^[0-9a-fA-F]{64}  ' + [regex]::Escape($asset) + '$') })
            if ($entries.Count -ne 1) { throw "Expected one checksum for $asset" }
            $expected = ($entries[0] -split '  ')[0]
            $actual = (Get-FileHash -LiteralPath $download -Algorithm SHA256).Hash
            if ($actual -ine $expected) { throw "Checksum mismatch for $asset" }
            Write-Host "${asset}: OK"
        }
        $release = Invoke-RestMethod -Uri "https://api.github.com/repos/RI-SE/curbpack/releases/tags/$version"
        $publishedAt = $release.published_at
        if ($publishedAt -is [datetime]) {
            $publishedAt = $publishedAt.ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ')
        }
        else {
            $publishedAt = [string]$publishedAt
        }
        if (-not (Test-PublishedAt $publishedAt)) { throw 'Could not read a valid release published_at.' }
        foreach ($program in $Programs) {
            $target = Join-Path $installDir "$program.exe"
            if (Test-Path -LiteralPath $target -PathType Container) { throw "Cannot replace directory $target" }
        }
        New-Item -ItemType Directory -Force -Path $installDir | Out-Null
        $staging = Join-Path $installDir ('.curbpack-install-' + [Guid]::NewGuid())
        New-Item -ItemType Directory -Path $staging | Out-Null
        foreach ($program in $Programs) {
            Copy-Item -LiteralPath (Join-Path $temporary "$program-windows-x64.exe") -Destination (Join-Path $staging "$program.exe")
        }
        try {
            $keepIdentity = Test-Path -LiteralPath (Join-Path $env:USERPROFILE '.curbpack\curbpack-studio.json') -PathType Leaf
            Write-UserInstallation $version $publishedAt $installDir $Programs ("updating to $version") -KeepIdentity:$keepIdentity
        }
        catch {
            throw 'Could not save the installation metadata.'
        }
        foreach ($program in $Programs) {
            $target = Join-Path $installDir "$program.exe"
            Move-Item -Force -LiteralPath (Join-Path $staging "$program.exe") -Destination $target
            Write-Host "Installed: $target"
        }
        try {
            Write-UserInstallation $version $publishedAt $installDir $Programs 'OK'
        }
        catch {
            throw 'Could not save the installation metadata.'
        }
        Set-InstallPath $installDir
        Write-Host 'Installation complete. Open a new terminal if the commands are not yet available.'
    }
    finally {
        Remove-Item -Recurse -Force -LiteralPath $temporary
        if ($staging -and (Test-Path -LiteralPath $staging)) { Remove-Item -Recurse -Force -LiteralPath $staging }
    }
}
