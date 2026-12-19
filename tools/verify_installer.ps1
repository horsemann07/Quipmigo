# CI-only smoke test on a disposable Windows Actions runner.
# First install -> synthetic task cache -> same-version in-place reinstall ->
# uninstall. Probe the installed executable and preserve user data throughout.
$ErrorActionPreference = 'Stop'
if ($env:GITHUB_ACTIONS -ne 'true') {
    throw 'Run this installer smoke test only on a disposable GitHub Actions runner.'
}
Set-Location (Split-Path -Parent $PSScriptRoot)
$version = (& .\.venv\Scripts\python.exe -c "from desktop.core import VERSION; print(VERSION)").Trim()
if ($LASTEXITCODE -ne 0) { throw 'Cannot determine build version.' }
$setup = (Resolve-Path "output/installer/Quipmigo-v$version-Windows-x64-Setup.exe").Path
$install = Join-Path $env:RUNNER_TEMP 'QuipmigoInstallerSmoke'
$data = Join-Path $env:LOCALAPPDATA 'Quipmigo'
$legacy = Join-Path $env:LOCALAPPDATA 'DexMate'
$exe = Join-Path $install 'Quipmigo.exe'
if ((Test-Path $install) -or (Test-Path $data) -or (Test-Path $legacy) -or
    (Test-Path (Join-Path $env:LOCALAPPDATA 'Programs\Quipmigo'))) {
    throw 'Smoke test requires a clean disposable user/profile with no existing application.'
}
function Invoke-CheckedProcess([string]$File, [string[]]$Arguments) {
    $p = Start-Process -FilePath $File -ArgumentList $Arguments -Wait -PassThru
    if ($p.ExitCode -ne 0) { throw "$File exited with $($p.ExitCode)." }
}
$argsInstall = @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-',"/DIR=`"$install`"")
Invoke-CheckedProcess $setup $argsInstall
if (!(Test-Path $exe)) { throw 'Installed executable missing.' }
Invoke-CheckedProcess $exe @('--check')

# Create synthetic application state in the normal separate data directory.
& .\.venv\Scripts\python.exe -c "from pathlib import Path; import os; from tasks.store import TaskStore; from desktop.core import Settings; p=Path(os.environ['LOCALAPPDATA'])/'Quipmigo'; t=TaskStore(p/'tasks.sqlite3'); t.add('installer smoke synthetic task'); Settings(theme='light').save(p/'settings.json')"
if ($LASTEXITCODE -ne 0) { throw 'Could not seed synthetic user data.' }
$db = Join-Path $data 'tasks.sqlite3'
$settings = Join-Path $data 'settings.json'
$beforeDb = (Get-FileHash $db).Hash
$beforeSettings = (Get-FileHash $settings).Hash
# Omit /DIR on reinstall: Setup must detect and reuse the previous location.
Invoke-CheckedProcess $setup @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/SP-')
if (!(Test-Path $exe)) { throw 'Previous application directory not reused.' }
Invoke-CheckedProcess $exe @('--check')
if ((Get-FileHash $db).Hash -ne $beforeDb -or (Get-FileHash $settings).Hash -ne $beforeSettings) {
    throw 'Reinstallation modified persisted task data or settings.'
}
$uninstall = Get-ChildItem -LiteralPath $install -Filter 'unins*.exe' | Select-Object -First 1
if (!$uninstall) { throw 'Uninstaller is missing.' }
Invoke-CheckedProcess $uninstall.FullName @('/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART')
if (Test-Path $exe) { throw 'Uninstall did not remove the application executable.' }
if ((Get-FileHash $db).Hash -ne $beforeDb -or (Get-FileHash $settings).Hash -ne $beforeSettings) {
    throw 'Uninstall did not preserve persisted task data and settings.'
}
Write-Host 'PASS: fresh installer, executable integrity, in-place reinstall, uninstall, preserved data.'
