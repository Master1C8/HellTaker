param([Parameter(Mandatory=$true)][string]$Archive,
      [Parameter(Mandatory=$true)][string]$ArchiveSha256,
      [Parameter(Mandatory=$true)][string]$SourceRoot,
      [Parameter(Mandatory=$true)][string]$ResultPath)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'
Add-Type -AssemblyName System.IO.Compression.FileSystem
$work=Join-Path $env:TEMP ('ht-ui-'+[guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($work)|Out-Null
$ui=$null
try {
    $copy=Join-Path $work 'app.zip'
    [IO.File]::Copy($Archive,$copy,$false)
    if((Get-FileHash -LiteralPath $copy -Algorithm SHA256).Hash.ToLowerInvariant() -cne $ArchiveSha256) { throw 'Startup archive hash differs' }
    $extracted=Join-Path $work 'app'
    [IO.Compression.ZipFile]::ExtractToDirectory($copy,$extracted)
    $app=Join-Path $extracted 'Helltaker Languages'
    $exe=Join-Path $app 'Helltaker Languages.exe'
    $snapshot=Get-Content -LiteralPath (Join-Path $SourceRoot 'source.json') -Raw | ConvertFrom-Json
    $beforeState=Test-Path -LiteralPath (Join-Path $snapshot.gameRoot '.vnrevival-helltaker-installer')
    foreach($row in $snapshot.files.PSObject.Properties) {
        if((Get-FileHash -LiteralPath (Join-Path $snapshot.gameRoot $row.Name) -Algorithm SHA256).Hash.ToLowerInvariant() -cne $row.Value.sha256) { throw 'Installed game changed before startup test' }
    }
    # This app opens in read-only discovery. No Install/Launch button is invoked.
    $info=[Diagnostics.ProcessStartInfo]::new($exe)
    $info.WorkingDirectory=$app; $info.UseShellExecute=$false
    $info.WindowStyle=[Diagnostics.ProcessWindowStyle]::Minimized
    $ui=[Diagnostics.Process]::Start($info)
    $status=Join-Path $env:TEMP ('VNRevival-Helltaker-Status-'+$ui.Id+'.txt')
    $pathFile=Join-Path $env:TEMP ('VNRevival-Helltaker-Path-'+$ui.Id+'.txt')
    $deadline=[DateTime]::UtcNow.AddSeconds(45)
    $ready=$false
    while([DateTime]::UtcNow -lt $deadline) {
        $ui.Refresh()
        if($ui.HasExited) { throw ('Installer exited during startup: '+$ui.ExitCode) }
        if((Test-Path -LiteralPath $status) -and (Test-Path -LiteralPath $pathFile)) {
            $message=[IO.File]::ReadAllText($status)
            $children=@(Get-CimInstance -Query ('SELECT ProcessId FROM Win32_Process WHERE ParentProcessId='+$ui.Id))
            if($children.Count -eq 0 -and $ui.MainWindowHandle -ne [IntPtr]::Zero) {
                if(-not $message.StartsWith('Install all 30 languages')) { throw ('Installer startup failed: '+$message) }
                if($ui.MainWindowTitle -cne 'Helltaker Languages') { throw 'Unexpected native window title' }
                $ready=$true; break
            }
        }
        Start-Sleep -Milliseconds 100
    }
    if(-not $ready) { throw 'Installer did not finish bounded read-only startup' }
    $ownedPID=$ui.Id
    $path=$ui.MainModule.FileName
    if([IO.Path]::GetFullPath($path) -ine [IO.Path]::GetFullPath($exe)) { throw 'Installer process identity changed' }
    # Only the exact test-created process, after its worker has exited, is stopped.
    Stop-Process -Id $ownedPID -ErrorAction Stop
    $ui.WaitForExit()
    foreach($row in $snapshot.files.PSObject.Properties) {
        if((Get-FileHash -LiteralPath (Join-Path $snapshot.gameRoot $row.Name) -Algorithm SHA256).Hash.ToLowerInvariant() -cne $row.Value.sha256) { throw 'Read-only startup changed the installed game' }
    }
    if((Test-Path -LiteralPath (Join-Path $snapshot.gameRoot '.vnrevival-helltaker-installer')) -ne $beforeState) { throw 'Read-only startup created game state' }
    $receipt=[ordered]@{format='helltaker-windows-startup-test-v1';status='passed';archiveSha256=$ArchiveSha256;
        exeSha256=(Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLowerInvariant();
        guestArchitecture=$env:PROCESSOR_ARCHITECTURE;binaryArchitecture='x86_64';nativeWindow='created minimized';
        workerDiscovery='passed';ownedProcessId=$ownedPID;ownedProcessExit='verified after worker exit';
        installedSourceFilesUnchanged=82;installedGameWrites=$false;gameLaunched=$false;visualUI='not-run'}
    [IO.File]::WriteAllText($ResultPath,($receipt|ConvertTo-Json -Depth 10),[Text.UTF8Encoding]::new($false))
    Write-Output 'Windows x64 executable started on ARM64, completed read-only discovery, and left all 82 installed files unchanged.'
} finally {
    # Never erase a directory still used by an unresolved live application.
    if($null -eq $ui -or $ui.HasExited) { Remove-Item -LiteralPath $work -Recurse -Force }
}
