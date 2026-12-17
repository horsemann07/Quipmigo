param([switch]$Show,[switch]$Demo,[switch]$Cpu)
$ErrorActionPreference = "Stop"
$opts = @()
if ($Show) {$opts += "--show"}
if ($Demo) {$opts += "--demo"}
if ($Cpu) {$opts += "--cpu"}
& "$PSScriptRoot\run.cmd" @opts
exit $LASTEXITCODE
