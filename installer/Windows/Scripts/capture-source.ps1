param([Parameter(Mandatory=$true)][string]$ProjectRoot,
      [Parameter(Mandatory=$true)][string]$GameRoot,
      [Parameter(Mandatory=$true)][string]$OutputRoot,
      [Parameter(Mandatory=$true)][string]$SteamManifest)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
if (Test-Path -LiteralPath $OutputRoot) { throw 'A source snapshot already exists; reconcile it before another capture.' }
$manifestText=Get-Content -LiteralPath $SteamManifest -Raw
$build=[regex]::Match($manifestText,'"buildid"\s+"([0-9]+)"').Groups[1].Value
if ([string]::IsNullOrEmpty($build)) { throw 'Steam build ID is missing.' }
$config=Get-Content -LiteralPath (Join-Path $ProjectRoot 'installer\Resources\PackageConfig.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$macData='helltaker_osx.app/Contents/Resources/Data/'
$paths=@($config.originals.PSObject.Properties.Name | ForEach-Object {
    if ($_.StartsWith($macData)) { 'Helltaker_Data/'+$_.Substring($macData.Length) } else { $_ }
}) + @('Helltaker.exe','Helltaker_Data/globalgamemanagers','Helltaker_Data/globalgamemanagers.assets')
$files=[ordered]@{}
# Verify the complete input inventory before creating the snapshot.
foreach ($path in $paths) {
    $source=Join-Path $GameRoot $path
    $item=Get-Item -LiteralPath $source
    if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -ne 0) { throw "Unexpected source reparse point: $path" }
    $files[$path]=[ordered]@{sha256=(Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant();bytes=$item.Length}
}
[IO.Directory]::CreateDirectory($OutputRoot) | Out-Null
foreach ($path in $paths) {
    $source=Join-Path $GameRoot $path
    $target=Join-Path $OutputRoot $path
    [IO.Directory]::CreateDirectory((Split-Path -Parent $target)) | Out-Null
    [IO.File]::Copy($source,$target,$false)
    $expected=$files[$path].sha256
    if ((Get-FileHash -LiteralPath $source -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expected -or
        (Get-FileHash -LiteralPath $target -Algorithm SHA256).Hash.ToLowerInvariant() -cne $expected) {
        throw "Source changed during capture: $path"
    }
}
$receipt=[ordered]@{format='helltaker-windows-original-snapshot-v1';steamAppID='1289310';steamBuildId=$build;
    gameRoot=$GameRoot;files=$files;gameLaunched=$false;installedGameWrites=$false}
[IO.File]::WriteAllText((Join-Path $OutputRoot 'source.json'),($receipt|ConvertTo-Json -Depth 20),[Text.UTF8Encoding]::new($false))
Write-Output ('Verified Windows source snapshot: '+$paths.Count+' files; Steam build '+$build)
