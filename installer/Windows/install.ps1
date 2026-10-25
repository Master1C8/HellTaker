# Adapted from Stardew's Windows PowerShell worker; no downloads or dependencies.
param(
    [Parameter(Mandatory=$true)][string]$BaseDirectory,
    [Parameter(Mandatory=$true)][string]$StatusFile,
    [Parameter(Mandatory=$true)][string]$GamePathFile,
    [Parameter(Mandatory=$true)][string]$LocaleFile,
    [ValidateSet('Discover','Install')][string]$Mode='Install',
    [string]$GamePath='',
    [string]$Locale='en'
)
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
try {
    $resources=Join-Path $BaseDirectory 'Resources'
    Import-Module (Join-Path $resources 'InstallerCore.psm1') -Force
    $config=Read-PackageConfig $resources
    $root=Find-GameFolder $GamePath
    if ($null -eq $root) { throw 'Helltaker was not found. Choose its Steam folder.' }
    if ($Mode -ceq 'Install') {
        Install-HelltakerLanguages -Root $root -Resources $resources -Locale $Locale -Config $config
        $message='All 30 language packs installed.'
    } else {
        $active=Get-ActiveLocale $root $config
        if ($null -ne $active) { $Locale=$active }
        $message='Install all 30 languages and choose the active language. Original files are backed up.'
    }
    [IO.File]::WriteAllText($GamePathFile,$root,[Text.UTF8Encoding]::new($false))
    [IO.File]::WriteAllText($LocaleFile,$Locale,[Text.UTF8Encoding]::new($false))
    [IO.File]::WriteAllText($StatusFile,$message,[Text.UTF8Encoding]::new($false))
    exit 0
} catch {
    [IO.File]::WriteAllText($StatusFile,$_.Exception.Message,[Text.UTF8Encoding]::new($false))
    exit 1
}
