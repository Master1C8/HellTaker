param([Parameter(Mandatory=$true)][string]$ModulePath,[Parameter(Mandatory=$true)][string]$ResultPath)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
Import-Module $ModulePath -Force
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$testRoot=Join-NativePath ([IO.Path]::GetTempPath()) ('HelltakerInstallerTests-'+[guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($testRoot) | Out-Null
$script:results=[Collections.Generic.List[object]]::new()
function Check([bool]$Value,[string]$Message) { if (-not $Value) { throw $Message } }
function Reject([string]$Expected,[scriptblock]$Action) {
    $caught=$false
    try { & $Action } catch {
        $caught=$true
        Check ($_.Exception.Message.Contains($Expected)) "Wrong rejection: $($_.Exception.Message); expected $Expected"
    }
    Check $caught "Missing rejection: $Expected"
}
function Bytes([string]$Text) { return ,([Text.Encoding]::UTF8.GetBytes($Text)) }
function Write-FixtureZip([string]$Folder,[string]$Archive) {
    $zip=[IO.Compression.ZipFile]::Open($Archive,[IO.Compression.ZipArchiveMode]::Create)
    try {
        foreach ($path in [IO.Directory]::GetFiles($Folder,'*',[IO.SearchOption]::AllDirectories)) {
            $relative=$path.Substring($Folder.Length+1).Replace('\','/')
            $entry=$zip.CreateEntry($relative)
            $entry.ExternalAttributes=[int]0x81a40000
            $stream=$entry.Open()
            try { $bytes=[IO.File]::ReadAllBytes($path); $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
        }
    } finally { $zip.Dispose() }
}
function Fixture {
    $base=Join-NativePath $testRoot ([guid]::NewGuid().ToString('N'))
    $game=Join-NativePath $base 'game'
    $resources=Join-NativePath $base 'Resources'
    $originals=[ordered]@{}
    foreach ($name in @('local/1.json','localHM/hm_0.json','Helltaker_Data/level0')) {
        Write-AtomicBytes $game $name (Bytes ('original '+$name))
        $originals[$name]=Get-Sha256 (Join-NativePath $game $name)
    }
    Write-AtomicBytes $game 'Helltaker.exe' (Bytes 'Non-runnable test marker; never execute')
    Write-AtomicBytes $game 'other-mod.txt' (Bytes 'preserve me')
    $identity=[ordered]@{'Helltaker.exe'=(Get-Sha256 (Join-NativePath $game 'Helltaker.exe'))}
    $packs=@()
    [IO.Directory]::CreateDirectory((Join-NativePath $resources 'Packs')) | Out-Null
    foreach ($code in @('ru','ja')) {
        $payload=Join-NativePath $base $code
        $files=[ordered]@{}
        foreach ($name in $originals.Keys) {
            Write-AtomicBytes $payload ('payload/'+$name) (Bytes ($code+' translated '+$name))
            $files[$name]=Get-Sha256 (Join-NativePath $payload ('payload/'+$name))
        }
        $zip=Join-NativePath $resources ('Packs/'+$code+'.zip')
        Write-FixtureZip $payload $zip
        $packs+=@{code=$code;nativeName=$code;archive=($code+'.zip');sha256=(Get-Sha256 $zip);files=$files}
    }
    $config=[ordered]@{schemaVersion=1;packageID='fun.vnrevival.helltaker.languages';version='0.1.0';steamAppID='1289310';steamBuildID='fixture';platform='windows';releaseReady=$false;originals=$originals;identity=$identity;languages=$packs}
    Write-JsonFile $resources 'PackageConfig.json' $config
    return [pscustomobject]@{base=$base;game=$game;resources=$resources;config=(Read-PackageConfig $resources);state=(Join-NativePath $game '.vnrevival-helltaker-installer')}
}
function Install($F,[string]$Code,[scriptblock]$After=$null,[switch]$Interrupted) {
    Install-HelltakerLanguages -Root $F.game -Resources $F.resources -Locale $Code -Config $F.config -AfterWrite $After -SimulateProcessInterruption:$Interrupted
}
function Test([string]$Name,[scriptblock]$Action) {
    $watch=[Diagnostics.Stopwatch]::StartNew()
    & $Action
    $script:results.Add([pscustomobject]@{name=$Name;status='passed';milliseconds=$watch.ElapsedMilliseconds})
    Write-Output ('PASS '+$Name)
}
try {
    Test 'install-switch-persist-repeat-restore' {
        $f=Fixture
        Install $f 'ru'; Assert-FileHashes $f.game $f.config.languages[0].files
        Check ((Get-ActiveLocale $f.game $f.config) -ceq 'ru') 'Initial selection not persisted'
        $sets=@(Get-ChildItem -LiteralPath (Join-NativePath $f.state 'packs') -Directory)
        Check ($sets.Count -eq 1) 'Expected one installed pack set'
        Check (@(Get-ChildItem -LiteralPath $sets[0].FullName -File).Count -eq 2) 'All languages not installed'
        Install $f 'ru'; Assert-FileHashes $f.game $f.config.languages[0].files
        Install $f 'ja'; Assert-FileHashes $f.game $f.config.languages[1].files
        Check ((Get-ActiveLocale $f.game $f.config) -ceq 'ja') 'Switched selection not persisted'
        Install $f 'en'; Assert-FileHashes $f.game $f.config.originals
        Check (([Text.Encoding]::UTF8.GetString((Read-CheckedBytes $f.game 'other-mod.txt'))) -ceq 'preserve me') 'Neighbor changed'
    }
    Test 'failure-between-writes-restores-previous-language' {
        $f=Fixture; Install $f 'ru'
        Reject 'injected disk failure' { Install $f 'ja' {param($n) if ($n -eq 2) { throw 'injected disk failure' }} }
        Assert-FileHashes $f.game $f.config.languages[0].files
        Check ((Get-ActiveLocale $f.game $f.config) -ceq 'ru') 'Failed write changed selection'
        Check (-not (Test-Path -LiteralPath (Join-NativePath $f.state 'transaction.json'))) 'Rollback journal not cleared'
    }
    Test 'restart-recovers-actual-partial-state' {
        $f=Fixture; Install $f 'ru'
        Reject 'interrupted process' { Install $f 'ja' {param($n) if ($n -eq 1) { throw 'interrupted process' }} -Interrupted }
        Check (Test-Path -LiteralPath (Join-NativePath $f.state 'transaction.json')) 'No pending journal'
        $first=$f.config.originals.PSObject.Properties.Name[0]
        Check ((Get-Sha256 (Join-NativePath $f.game $first)) -ceq $f.config.languages[1].files.$first) 'No partial write occurred'
        Import-Module $ModulePath -Force
        Install $f 'ja'; Assert-FileHashes $f.game $f.config.languages[1].files
    }
    Test 'external-change-blocks-recovery-and-is-preserved' {
        $f=Fixture; Install $f 'ru'
        Reject 'interruption' { Install $f 'ja' {throw 'interruption'} -Interrupted }
        Write-AtomicBytes $f.game 'local/1.json' (Bytes 'external edit')
        Reject 'Recovery found a file changed by another tool' { Install $f 'ja' }
        Check (([Text.Encoding]::UTF8.GetString((Read-CheckedBytes $f.game 'local/1.json'))) -ceq 'external edit') 'External edit overwritten'
        Check (Test-Path -LiteralPath (Join-NativePath $f.state 'transaction.json')) 'Recovery evidence discarded'
    }
    Test 'unsupported-originals-and-unknown-locale-reject-before-state' {
        $f=Fixture
        Reject 'Unknown language' { Install $f 'xx' }
        Check (-not (Test-Path -LiteralPath $f.state)) 'Unknown locale mutated state'
        $before=Read-CheckedBytes $f.game 'local/1.json'
        Write-AtomicBytes $f.game 'local/1.json' (Bytes 'other localization')
        Reject 'changed by another mod' { Install $f 'ru' }
        Check (-not (Test-Path -LiteralPath $f.state)) 'Unknown original mutated state'
        Write-AtomicBytes $f.game 'local/1.json' $before
        Install $f 'ru'; Assert-FileHashes $f.game $f.config.languages[0].files
    }
    Test 'corrupt-archive-and-backup-reject' {
        $f=Fixture
        $archive=Join-NativePath $f.resources 'Packs/ru.zip'; $before=[IO.File]::ReadAllBytes($archive)
        [IO.File]::WriteAllText($archive,'damaged')
        Reject 'Bundled archive is damaged' { Install $f 'ru' }
        Check (-not (Test-Path -LiteralPath $f.state)) 'Corrupt archive published state'
        Assert-FileHashes $f.game $f.config.originals
        [IO.File]::WriteAllBytes($archive,$before)
        Install $f 'ru'
        Write-AtomicBytes $f.state 'originals/local/1.json' (Bytes 'damaged backup')
        Reject 'changed by another mod' { Install $f 'en' }
        Assert-FileHashes $f.game $f.config.languages[0].files
    }
    Test 'foreign-state-folder-preserved' {
        $f=Fixture
        Write-AtomicBytes $f.state 'keep.txt' (Bytes 'foreign folder')
        Reject 'Expected a regular file' { Install $f 'ru' }
        Check (([Text.Encoding]::UTF8.GetString((Read-CheckedBytes $f.state 'keep.txt'))) -ceq 'foreign folder') 'Foreign state changed'
        Assert-FileHashes $f.game $f.config.originals
    }
    Test 'junction-rejects-before-mutation' {
        $f=Fixture
        $original=Join-NativePath $f.game 'local'; $target=Join-NativePath $f.base 'outside'
        Move-Item -LiteralPath $original -Destination $target
        New-Item -ItemType Junction -Path $original -Target $target | Out-Null
        Reject 'reparse point' { Install $f 'ru' }
        Check (-not (Test-Path -LiteralPath $f.state)) 'Junction created state'
        Check ((Get-Sha256 (Join-NativePath $target '1.json')) -ceq $f.config.originals.'local/1.json') 'Junction target changed'
        [IO.Directory]::Delete($original)
    }
    Test 'new-version-failure-restores-previous-version' {
        $f=Fixture; Install $f 'ru'
        $oldFiles=$f.config.languages[0].files | ConvertTo-Json -Depth 10 | ConvertFrom-Json
        $sets=@(Get-ChildItem -LiteralPath (Join-NativePath $f.state 'packs') -Directory)
        $oldArchive=Get-Sha256 (Join-NativePath $sets[0].FullName 'ru.zip')
        Write-AtomicBytes (Join-NativePath $f.base 'ru') 'payload/local/1.json' (Bytes 'new translation package version')
        $archive=Join-NativePath $f.resources 'Packs/ru.zip'
        [IO.File]::Delete($archive)
        Write-FixtureZip (Join-NativePath $f.base 'ru') $archive
        $f.config.languages[0].sha256=Get-Sha256 $archive
        $f.config.languages[0].files.'local/1.json'=Get-Sha256 (Join-NativePath $f.base 'ru/payload/local/1.json')
        $f.config.version='0.1.1'
        Write-JsonFile $f.resources 'PackageConfig.json' $f.config
        $f.config=Read-PackageConfig $f.resources
        Reject 'update failed' { Install $f 'ru' {param($n) if ($n -eq 2) { throw 'update failed' }} }
        Assert-FileHashes $f.game $oldFiles
        Check ((Get-Sha256 (Join-NativePath $sets[0].FullName 'ru.zip')) -ceq $oldArchive) 'Previous archive set overwritten'
        Check (@(Get-ChildItem -LiteralPath (Join-NativePath $f.state 'packs') -Directory).Count -eq 2) 'New archive set was not published separately'
        Install $f 'ru'; Assert-FileHashes $f.game $f.config.languages[0].files
        Install $f 'en'; Assert-FileHashes $f.game $f.config.originals
    }
    Test 'exclusive-writer-lock-rejects-duplicate-installation' {
        $f=Fixture
        $hash=[Security.Cryptography.SHA256]::Create()
        try { $id=-join ($hash.ComputeHash([Text.Encoding]::UTF8.GetBytes($f.game.ToLowerInvariant())) | ForEach-Object { $_.ToString('x2') }) }
        finally { $hash.Dispose() }
        $path=Join-NativePath ([IO.Path]::GetTempPath()) ('vnrevival-helltaker-'+$id+'.lock')
        $held=[IO.FileStream]::new($path,[IO.FileMode]::OpenOrCreate,[IO.FileAccess]::ReadWrite,[IO.FileShare]::None)
        try {
            Reject 'already running' { Install $f 'ru' }
            Check (-not (Test-Path -LiteralPath $f.state)) 'Competing install created state'
        } finally { $held.Dispose() }
        Install $f 'ru'; Assert-FileHashes $f.game $f.config.languages[0].files
    }
    Test 'unsafe-zip-path-rejects-after-valid-checksum' {
        $f=Fixture
        $path=Join-NativePath $f.resources 'Packs/ru.zip'
        [IO.File]::Delete($path)
        $zip=[IO.Compression.ZipFile]::Open($path,[IO.Compression.ZipArchiveMode]::Create)
        try {
            $entry=$zip.CreateEntry('../escape.txt'); $entry.ExternalAttributes=[int]0x81a40000
            $stream=$entry.Open()
            try { $bytes=Bytes 'unsafe member'; $stream.Write($bytes,0,$bytes.Length) } finally { $stream.Dispose() }
        } finally { $zip.Dispose() }
        # Satisfy the earlier checksum guard so the intended path guard is tested.
        $f.config.languages[0].sha256=Get-Sha256 $path
        Reject 'Unsafe package path' { Install $f 'ru' }
        Assert-FileHashes $f.game $f.config.originals
    }
    $receipt=[pscustomobject]@{format='helltaker-windows-core-tests-v1';status='passed';tests=$script:results.ToArray();count=$script:results.Count;gameLaunched=$false;realGameWrites=$false;moduleSha256=(Get-Sha256 $ModulePath)}
    [IO.File]::WriteAllText($ResultPath,($receipt|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
    Write-Output ('All '+$script:results.Count+' Windows core tests passed.')
} finally { Remove-Item -LiteralPath $testRoot -Recurse -Force }
