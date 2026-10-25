param([Parameter(Mandatory=$true)][string]$Archive,
      [Parameter(Mandatory=$true)][string]$ArchiveSha256,
      [Parameter(Mandatory=$true)][string]$SourceRoot,
      [Parameter(Mandatory=$true)][string]$ResultPath)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$work=Join-Path $env:TEMP ('ht-delivered-'+[guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($work)|Out-Null
$watch=[Diagnostics.Stopwatch]::StartNew()
try {
    $copy=Join-Path $work 'delivered.zip'
    [IO.File]::Copy($Archive,$copy,$false)
    if((Get-FileHash -LiteralPath $copy -Algorithm SHA256).Hash.ToLowerInvariant() -cne $ArchiveSha256) { throw 'Delivered archive hash changed' }
    $extracted=Join-Path $work 'app'
    [IO.Compression.ZipFile]::ExtractToDirectory($copy,$extracted)
    $app=Join-Path $extracted 'Helltaker Languages'
    $resources=Join-Path $app 'Resources'
    Import-Module (Join-Path $resources 'InstallerCore.psm1') -Force
    $config=Read-PackageConfig $resources
    Assert-Condition ($config.languages.Count -eq 30 -and @($config.originals.PSObject.Properties).Count -eq 79) 'Incomplete delivered package'
    $snapshot=Get-Content -LiteralPath (Join-Path $SourceRoot 'source.json') -Raw | ConvertFrom-Json
    $game=Join-NativePath $work 'game'
    foreach($row in @($config.originals.PSObject.Properties)+@($config.identity.PSObject.Properties)) {
        $target=Get-CheckedPath $game $row.Name
        [IO.Directory]::CreateDirectory((Get-ParentPath $target))|Out-Null
        [IO.File]::Copy((Join-Path $SourceRoot $row.Name),$target,$false)
    }
    Write-AtomicBytes $game 'other-mod.txt' ([Text.Encoding]::UTF8.GetBytes('untouched neighboring mod'))
    function Invoke-DeliveredWorker([string]$Mode,[string]$Locale,[string]$Target='') {
        $status=Join-Path $work 'worker-status.txt'
        $pathFile=Join-Path $work 'worker-path.txt'
        $localeFile=Join-Path $work 'worker-locale.txt'
        $script=Join-Path $resources 'install.ps1'
        $powershell=Join-Path $env:SystemRoot 'System32\WindowsPowerShell\v1.0\powershell.exe'
        $arguments='-NoLogo -NoProfile -NonInteractive -ExecutionPolicy Bypass -File "'+$script+'" -BaseDirectory "'+$app+'" -StatusFile "'+$status+'" -GamePathFile "'+$pathFile+'" -LocaleFile "'+$localeFile+'" -Mode '+$Mode+' -Locale '+$Locale
        if (-not [string]::IsNullOrEmpty($Target)) { $arguments+=' -GamePath "'+$Target+'"' }
        $info=[Diagnostics.ProcessStartInfo]::new($powershell,$arguments)
        $info.UseShellExecute=$false; $info.CreateNoWindow=$true
        $process=[Diagnostics.Process]::Start($info)
        try { $process.WaitForExit(); Assert-Condition ($process.ExitCode -eq 0) ('Delivered worker failed: '+[IO.File]::ReadAllText($status)) }
        finally { $process.Dispose() }
        return [pscustomobject]@{root=[IO.File]::ReadAllText($pathFile);locale=[IO.File]::ReadAllText($localeFile)}
    }
    # Exercise the exact native worker entry point, including omitted GamePath.
    $discovered=Invoke-DeliveredWorker 'Discover' 'en'
    Assert-Condition ($discovered.root -ieq (ConvertTo-NativePath $snapshot.gameRoot)) 'Steam discovery selected a different game'
    $chosen=Invoke-DeliveredWorker 'Discover' 'en' $game
    Assert-Condition ($chosen.root -ceq $game) 'Explicit game-folder selection differs'
    $installed=Invoke-DeliveredWorker 'Install' 'ru' $game
    Assert-Condition ($installed.locale -ceq 'ru') 'Worker did not record the selected locale'
    Assert-FileHashes $game (@($config.languages | Where-Object code -CEQ 'ru')[0].files)
    Write-Output 'Delivered native worker: Steam discovery, explicit folder selection and installation passed.'
    $results=@()
    foreach($pack in $config.languages) {
        Install-HelltakerLanguages -Root $game -Resources $resources -Locale $pack.code -Config $config
        Assert-FileHashes $game $pack.files
        Import-Module (Join-Path $resources 'InstallerCore.psm1') -Force
        Assert-Condition ((Get-ActiveLocale $game $config) -ceq $pack.code) 'Selection did not survive adapter reload'
        $results+=@{locale=$pack.code;status='passed';verifiedPayloadFiles=79}
        Write-Output ('Delivered Windows pack verified: '+$pack.code+', 79 files')
    }
    Install-HelltakerLanguages -Root $game -Resources $resources -Locale 'en' -Config $config
    Assert-FileHashes $game $config.originals
    Assert-Condition ((Get-ActiveLocale $game $config) -ceq 'en') 'Original selection not persisted'
    Assert-Condition (([Text.Encoding]::UTF8.GetString((Read-CheckedBytes $game 'other-mod.txt'))) -ceq 'untouched neighboring mod') 'Neighboring file changed'
    $receipt=[ordered]@{format='helltaker-windows-delivered-tests-v1';status='passed';archiveSha256=$ArchiveSha256;
        locales=$results;localeCount=30;payloadFilesPerLocale=79;englishOriginalRestoration='passed';restartPersistence='passed';
        moduleSha256=(Get-Sha256 (Join-Path $resources 'InstallerCore.psm1'));seconds=$watch.Elapsed.TotalSeconds;
        workerEntryPoint='passed';steamDiscovery='read-only passed';explicitFolderSelection='passed';
        gameLaunched=$false;installedGameWrites=$false;sourceSnapshotSha256=(Get-FileHash -LiteralPath (Join-Path $SourceRoot 'source.json') -Algorithm SHA256).Hash.ToLowerInvariant()}
    [IO.File]::WriteAllText($ResultPath,($receipt|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
    Write-Output 'All 30 delivered Windows packs and original restoration passed.'
} finally { Remove-Item -LiteralPath $work -Recurse -Force }
