Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not ('VNRevival.Helltaker.AtomicIO' -as [type])) {
    # PowerShell coerces a null string argument into an empty string. Keep the
    # optional backup argument genuinely null for the framework's atomic API.
    Add-Type -TypeDefinition @'
namespace VNRevival.Helltaker {
    public static class AtomicIO {
        public static void Replace(string source, string destination) {
            System.IO.File.Replace(source, destination, null);
        }
    }
}
'@
}

# Windows PowerShell's .NET compatibility mode still enforces MAX_PATH on plain
# paths. Use supported extended paths for file IO, retaining all reparse guards.
function ConvertTo-NativePath([string]$Path) {
    if ($Path.StartsWith('\\?\')) { return [IO.Path]::GetFullPath($Path) }
    Assert-Condition (-not $Path.StartsWith('\\.\')) 'Device paths are not game folders.'
    $full=[IO.Path]::GetFullPath($Path)
    if ($full.StartsWith('\\')) { return '\\?\UNC\'+$full.Substring(2) }
    return '\\?\'+$full
}

function Join-NativePath([string]$Root,[string]$Child) {
    return [IO.Path]::Combine((ConvertTo-NativePath $Root),$Child.Replace('/','\'))
}

function Get-ParentPath([string]$Path) { return [IO.Path]::GetDirectoryName($Path) }

function Assert-Condition([bool]$Condition, [string]$Message) {
    if (-not $Condition) { throw $Message }
}

function Get-Sha256([string]$Path) {
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-CheckedPath([string]$Root, [string]$Relative) {
    Assert-Condition (-not [IO.Path]::IsPathRooted($Relative) -and $Relative -notmatch '\\|:' -and
        @($Relative.Split('/') | Where-Object { $_ -in @('', '.', '..') }).Count -eq 0) "Unsafe package path: $Relative"
    $full = Join-NativePath $Root $Relative.Replace('/', '\')
    $cursor = $full
    while (-not [string]::IsNullOrEmpty($cursor)) {
        if (Test-Path -LiteralPath $cursor) {
            $item = Get-Item -LiteralPath $cursor -Force
            Assert-Condition (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -eq 0) "A reparse point is not safe to replace: $cursor"
        }
        $parent = Get-ParentPath $cursor
        if ($parent -eq $cursor) { break }
        $cursor = $parent
    }
    return $full
}

function Read-CheckedBytes([string]$Root, [string]$Relative) {
    $path = Get-CheckedPath $Root $Relative
    Assert-Condition (Test-Path -LiteralPath $path -PathType Leaf) "Expected a regular file: $Relative"
    return ,([IO.File]::ReadAllBytes($path))
}

function Write-AtomicBytes([string]$Root, [string]$Relative, [byte[]]$Bytes) {
    $path = Get-CheckedPath $Root $Relative
    $parent = Get-ParentPath $path
    [IO.Directory]::CreateDirectory($parent) | Out-Null
    $temporary = Join-NativePath $parent ('.vnrevival-write-' + [guid]::NewGuid().ToString('N'))
    try {
        $stream = [IO.FileStream]::new($temporary, [IO.FileMode]::CreateNew, [IO.FileAccess]::Write, [IO.FileShare]::None)
        try { $stream.Write($Bytes, 0, $Bytes.Length); $stream.Flush($true) } finally { $stream.Dispose() }
        if (Test-Path -LiteralPath $path) { [VNRevival.Helltaker.AtomicIO]::Replace($temporary, $path) }
        else { [IO.File]::Move($temporary, $path) }
    } finally { if (Test-Path -LiteralPath $temporary) { [IO.File]::Delete($temporary) } }
}

function Read-JsonFile([string]$Root, [string]$Relative) {
    $bytes = Read-CheckedBytes $Root $Relative
    return ([Text.Encoding]::UTF8.GetString($bytes) | ConvertFrom-Json)
}

function Write-JsonFile([string]$Root, [string]$Relative, $Object) {
    $text = ConvertTo-Json -InputObject $Object -Depth 30
    Write-AtomicBytes $Root $Relative ([Text.UTF8Encoding]::new($false).GetBytes($text))
}

function Assert-FileHashes([string]$Root, $Files) {
    foreach ($row in $Files.PSObject.Properties) {
        $path = Get-CheckedPath $Root $row.Name
        Assert-Condition ((Get-Sha256 $path) -eq $row.Value) "File differs from the supported version or was changed by another mod: $($row.Name)"
    }
}

function Assert-GameClosed {
    Assert-Condition (@(Get-Process -Name Helltaker -ErrorAction SilentlyContinue).Count -eq 0) 'Close Helltaker before installing or changing its language.'
}

function Read-PackageConfig([string]$Resources) {
    $config = Read-JsonFile $Resources 'PackageConfig.json'
    Assert-Condition ($config.schemaVersion -eq 1 -and $config.packageID -eq 'fun.vnrevival.helltaker.languages' -and
        $config.steamAppID -eq '1289310' -and $config.platform -eq 'windows') 'Invalid Helltaker Windows package identity.'
    $codes = @($config.languages | ForEach-Object { $_.code })
    Assert-Condition ($codes.Count -gt 0 -and @($codes | Select-Object -Unique).Count -eq $codes.Count -and $codes -notcontains 'en') 'Invalid language inventory.'
    $inventory = @($config.originals.PSObject.Properties.Name | Sort-Object)
    foreach ($pack in $config.languages) {
        Assert-Condition ($pack.archive -ceq ($pack.code + '.zip') -and $pack.code -notmatch '[\\/:]') 'Unsafe archive identity.'
        $keys = @($pack.files.PSObject.Properties.Name | Sort-Object)
        Assert-Condition (($keys -join "`n") -ceq ($inventory -join "`n")) "Incomplete payload: $($pack.code)"
        foreach ($hash in @($pack.sha256) + @($pack.files.PSObject.Properties.Value)) {
            Assert-Condition ($hash -cmatch '^[a-f0-9]{64}$') 'Invalid archive fingerprint.'
        }
    }
    foreach ($path in $inventory + @($config.identity.PSObject.Properties.Name)) {
        Get-CheckedPath $Resources $path | Out-Null
    }
    return $config
}

# Adapted from the pinned Stardew Windows installer's registry/library discovery.
function Resolve-GameFolder([string]$Candidate) {
    if ([string]::IsNullOrWhiteSpace($Candidate)) { return $null }
    if ([IO.Path]::GetExtension($Candidate) -ieq '.exe') { $Candidate = Get-ParentPath $Candidate }
    $full = ConvertTo-NativePath $Candidate
    if ((Test-Path -LiteralPath (Join-NativePath $full 'Helltaker.exe') -PathType Leaf) -and
        (Test-Path -LiteralPath (Join-NativePath $full 'Helltaker_Data') -PathType Container)) { return $full }
    return $null
}

function Find-GameFolder([string]$RequestedPath = '') {
    if (-not [string]::IsNullOrWhiteSpace($RequestedPath)) {
        $resolved = Resolve-GameFolder $RequestedPath
        Assert-Condition ($null -ne $resolved) 'Helltaker was not found in the selected folder.'
        return $resolved
    }
    $roots = [Collections.Generic.List[string]]::new()
    foreach ($key in @('HKCU:\Software\Valve\Steam','HKLM:\SOFTWARE\WOW6432Node\Valve\Steam','HKLM:\SOFTWARE\Valve\Steam')) {
        try {
            $properties = Get-ItemProperty -LiteralPath $key -ErrorAction Stop
            foreach ($name in @('SteamPath','InstallPath')) {
                $value = $properties.PSObject.Properties[$name]
                if ($null -ne $value -and -not [string]::IsNullOrWhiteSpace([string]$value.Value)) { $roots.Add([string]$value.Value) }
            }
        } catch { }
    }
    foreach ($prefix in @(${env:ProgramFiles(x86)},$env:ProgramFiles)) {
        if ($prefix) { $roots.Add((Join-NativePath $prefix 'Steam')) }
    }
    foreach ($root in @($roots.ToArray())) {
        $vdf = Join-NativePath $root 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf -PathType Leaf) {
            foreach ($match in [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"')) {
                $roots.Add($match.Groups[1].Value.Replace('\\','\'))
            }
        }
    }
    foreach ($library in @($roots.ToArray() | Select-Object -Unique)) {
        $candidate = Resolve-GameFolder (Join-NativePath $library 'steamapps\common\Helltaker')
        if ($null -ne $candidate) { return $candidate }
    }
    return $null
}

function New-InstalledState($Config, [string]$Locale, $Files) {
    return [pscustomobject]@{ packageID=$Config.packageID; schemaVersion=1; siteLocale=$Locale; runtimeCode=$Locale; files=$Files }
}

function Assert-OwnedState($Config, $State) {
    Assert-Condition ($State.packageID -ceq $Config.packageID -and $State.schemaVersion -eq 1 -and
        $State.siteLocale -ceq $State.runtimeCode -and ($State.siteLocale -eq 'en' -or
        @($Config.languages | Where-Object code -CEQ $State.siteLocale).Count -eq 1)) 'This folder is not owned by this installer.'
    Assert-Condition ((@($State.files.PSObject.Properties.Name | Sort-Object) -join "`n") -ceq
        (@($Config.originals.PSObject.Properties.Name | Sort-Object) -join "`n")) 'Owned file inventory differs.'
}

function Get-ActiveLocale([string]$Root, $Config) {
    $stateRoot = Get-CheckedPath $Root '.vnrevival-helltaker-installer'
    if (-not (Test-Path -LiteralPath $stateRoot)) { return $null }
    $state = Read-JsonFile $stateRoot 'state.json'
    Assert-OwnedState $Config $state
    return $state.siteLocale
}

function Initialize-PackSet([string]$StateRoot, [string]$Resources, $Config) {
    $description = (@($Config.languages | Sort-Object code | ForEach-Object { $_.code + ':' + $_.sha256 }) -join "`n")
    $hash = [Security.Cryptography.SHA256]::Create()
    try { $id = -join ($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($description)) | ForEach-Object { $_.ToString('x2') }) }
    finally { $hash.Dispose() }
    $parent = Get-CheckedPath $StateRoot 'packs'
    $destination = Get-CheckedPath $parent $id
    if (-not (Test-Path -LiteralPath $destination)) {
        [IO.Directory]::CreateDirectory($parent) | Out-Null
        $staging = Join-NativePath $parent ('.new-' + [guid]::NewGuid().ToString('N'))
        [IO.Directory]::CreateDirectory($staging) | Out-Null
        try {
            foreach ($pack in $Config.languages) {
                $source = Get-CheckedPath (Join-NativePath $Resources 'Packs') $pack.archive
                Assert-Condition ((Get-Sha256 $source) -ceq $pack.sha256) "Bundled archive is damaged: $($pack.code)"
                $target = Join-NativePath $staging $pack.archive
                [IO.File]::Copy($source,$target,$false)
                Assert-Condition ((Get-Sha256 $target) -ceq $pack.sha256) 'Staged archive changed.'
            }
            [IO.Directory]::Move($staging,$destination)
        } finally { if (Test-Path -LiteralPath $staging) { Remove-Item -LiteralPath $staging -Recurse -Force } }
    }
    foreach ($pack in $Config.languages) {
        Assert-Condition ((Get-Sha256 (Get-CheckedPath $destination $pack.archive)) -ceq $pack.sha256) "Installed language archive changed: $($pack.code)"
    }
    return $destination
}

function Initialize-OwnedFolder([string]$Root, [string]$StateRoot, [string]$Resources, $Config) {
    Assert-FileHashes $Root $Config.originals
    $staging = Join-NativePath $Root ('.vnrevival-helltaker-installer.new-' + [guid]::NewGuid().ToString('N'))
    [IO.Directory]::CreateDirectory($staging) | Out-Null
    try {
        foreach ($row in $Config.originals.PSObject.Properties) {
            Write-AtomicBytes $staging ('originals/' + $row.Name) (Read-CheckedBytes $Root $row.Name)
        }
        Assert-FileHashes (Join-NativePath $staging 'originals') $Config.originals
        Initialize-PackSet $staging $Resources $Config | Out-Null
        Write-JsonFile $staging 'state.json' (New-InstalledState $Config 'en' $Config.originals)
        Assert-GameClosed
        Assert-FileHashes $Root $Config.originals
        [IO.Directory]::Move($staging,$StateRoot)
    } finally { if (Test-Path -LiteralPath $staging) { Remove-Item -LiteralPath $staging -Recurse -Force } }
}

function Restore-PendingTransaction([string]$Root, [string]$StateRoot, $Config) {
    $journal = Get-CheckedPath $StateRoot 'transaction.json'
    if (-not (Test-Path -LiteralPath $journal)) { return }
    $transaction = Read-JsonFile $StateRoot 'transaction.json'
    Assert-OwnedState $Config $transaction.previous
    Assert-OwnedState $Config $transaction.next
    $rollback = Join-NativePath $StateRoot 'rollback'
    Assert-FileHashes $rollback $transaction.previous.files
    foreach ($row in $Config.originals.PSObject.Properties) {
        $current = Get-Sha256 (Get-CheckedPath $Root $row.Name)
        Assert-Condition ($current -ceq $transaction.previous.files.($row.Name) -or $current -ceq $transaction.next.files.($row.Name)) "Recovery found a file changed by another tool: $($row.Name)"
    }
    foreach ($row in $Config.originals.PSObject.Properties) {
        Assert-GameClosed
        Write-AtomicBytes $Root $row.Name (Read-CheckedBytes $rollback $row.Name)
    }
    Assert-FileHashes $Root $transaction.previous.files
    Write-JsonFile $StateRoot 'state.json' $transaction.previous
    [IO.File]::Delete($journal)
}

function Expand-VerifiedPack([string]$Archive, [string]$ExpectedHash, [string]$Destination, $Files) {
    Add-Type -AssemblyName System.IO.Compression
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    Assert-Condition ((Get-Sha256 $Archive) -ceq $ExpectedHash) 'Archive checksum differs.'
    $zip = [IO.Compression.ZipFile]::OpenRead($Archive)
    try {
        $seen = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
        foreach ($entry in $zip.Entries) {
            Assert-Condition ($seen.Add($entry.FullName)) 'Duplicate ZIP member.'
            Get-CheckedPath $Destination $entry.FullName | Out-Null
            $mode = ($entry.ExternalAttributes -shr 16) -band 0xF000
            Assert-Condition ($mode -eq 0x8000) 'ZIP member is not a regular file.'
        }
        # Framework ExtractToDirectory rejects extended destinations in Windows
        # PowerShell's legacy path mode. Keep the checked extended-path writer
        # for every entry instead of shortening paths or weakening validation.
        foreach ($entry in $zip.Entries) {
            $input=$entry.Open()
            $buffer=[IO.MemoryStream]::new()
            try {
                $input.CopyTo($buffer)
                Write-AtomicBytes $Destination $entry.FullName ($buffer.ToArray())
            } finally { $input.Dispose(); $buffer.Dispose() }
        }
    } finally { $zip.Dispose() }
    $payload = Join-NativePath $Destination 'payload'
    Assert-FileHashes $payload $Files
    return $payload
}

function Install-HelltakerLanguages {
    param([string]$Root, [string]$Resources, [string]$Locale, $Config,
        [scriptblock]$AfterWrite = $null, [switch]$SimulateProcessInterruption)
    $codes = @($Config.languages | ForEach-Object { $_.code })
    Assert-Condition ($Locale -ceq 'en' -or $codes -ccontains $Locale) "Unknown language: $Locale"
    Assert-GameClosed
    Assert-Condition ($null -ne (Resolve-GameFolder $Root)) 'Helltaker was not found.'
    $Root = ConvertTo-NativePath $Root
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { $lockID = -join ($hasher.ComputeHash([Text.Encoding]::UTF8.GetBytes($Root.ToLowerInvariant())) | ForEach-Object { $_.ToString('x2') }) }
    finally { $hasher.Dispose() }
    $lockPath = Join-NativePath ([IO.Path]::GetTempPath()) ('vnrevival-helltaker-' + $lockID + '.lock')
    try { $lock = [IO.FileStream]::new($lockPath,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None) }
    catch { throw 'Another Helltaker installation is already running.' }
    $unpacked = Join-NativePath ([IO.Path]::GetTempPath()) ('helltaker-pack-' + [guid]::NewGuid().ToString('N'))
    try {
        Assert-FileHashes $Root $Config.identity
        $stateRoot = Get-CheckedPath $Root '.vnrevival-helltaker-installer'
        if (-not (Test-Path -LiteralPath $stateRoot)) { Initialize-OwnedFolder $Root $stateRoot $Resources $Config }
        Assert-OwnedState $Config (Read-JsonFile $stateRoot 'state.json')
        Assert-FileHashes (Join-NativePath $stateRoot 'originals') $Config.originals
        Restore-PendingTransaction $Root $stateRoot $Config
        $previous = Read-JsonFile $stateRoot 'state.json'
        Assert-FileHashes $Root $previous.files
        $packs = Initialize-PackSet $stateRoot $Resources $Config
        $pack = @($Config.languages | Where-Object code -CEQ $Locale)
        if ($Locale -ceq 'en') { $payload=Join-NativePath $stateRoot 'originals'; $files=$Config.originals }
        else {
            Assert-Condition ($pack.Count -eq 1) 'Ambiguous locale.'
            $files=$pack[0].files
            $payload=Expand-VerifiedPack (Join-NativePath $packs $pack[0].archive) $pack[0].sha256 $unpacked $files
        }
        $next=New-InstalledState $Config $Locale $files
        Assert-FileHashes $payload $files
        $rollback=Get-CheckedPath $stateRoot 'rollback'
        if (Test-Path -LiteralPath $rollback) { Remove-Item -LiteralPath $rollback -Recurse -Force }
        foreach ($row in $previous.files.PSObject.Properties) {
            Write-AtomicBytes $rollback $row.Name (Read-CheckedBytes $Root $row.Name)
        }
        Assert-FileHashes $rollback $previous.files
        Assert-GameClosed
        Assert-FileHashes $Root $previous.files
        Write-JsonFile $stateRoot 'transaction.json' ([pscustomobject]@{ previous=$previous; next=$next })
        try {
            $count=0
            foreach ($row in $next.files.PSObject.Properties) {
                Assert-GameClosed
                Assert-Condition ((Get-Sha256 (Get-CheckedPath $Root $row.Name)) -ceq $previous.files.($row.Name)) "File changed during installation: $($row.Name)"
                Write-AtomicBytes $Root $row.Name (Read-CheckedBytes $payload $row.Name)
                $count++
                if ($null -ne $AfterWrite) { & $AfterWrite $count }
            }
            Assert-FileHashes $Root $next.files
            Write-JsonFile $stateRoot 'state.json' $next
            [IO.File]::Delete((Join-NativePath $stateRoot 'transaction.json'))
        } catch {
            if ($SimulateProcessInterruption) { throw }
            $originalError=$_
            try { Restore-PendingTransaction $Root $stateRoot $Config }
            catch { throw "Installation stopped; recovery is pending. Close the game and retry. $($_.Exception.Message)" }
            throw $originalError
        }
    } finally {
        if (Test-Path -LiteralPath $unpacked) { Remove-Item -LiteralPath $unpacked -Recurse -Force }
        $lock.Dispose()
    }
}

Export-ModuleMember -Function *
