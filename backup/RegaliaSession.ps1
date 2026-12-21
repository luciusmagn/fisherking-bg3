param([switch]$Arm,[switch]$Watch)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$base="$env:LOCALAPPDATA/Larian Studios/Baldur's Gate 3"
$game="C:/Program Files (x86)/Steam/steamapps/common/Baldurs Gate 3"
$pak="$base/Mods/Fisherking.pak"
$profile="$base/PlayerProfiles/Public/modsettings.lsx"
$graphics="$base/graphicSettings.lsx"
$settings="$game/bin/ScriptExtenderSettings.json"
$trial='build/71cde4f3-7f53-4bdd-b166-3df4c79a41a2/trial.pak'
function Test-IdenticalFile($first,$second){return ((Get-FileHash -LiteralPath $first).Hash -eq (Get-FileHash -LiteralPath $second).Hash)}
if ($Watch){
 $proc=Get-Process -Name bg3_dx11 -ErrorAction Stop
 $log="backup/regalia-$($proc.Id).txt"
 'Waiting for test exit'| Set-Content $log
 $proc.WaitForExit()
 Start-Sleep 4
 . "$PSScriptRoot/RegaliaSession.ps1" | Out-String | Add-Content $log
 return
}
if(Get-Process bg3,bg3_dx11 -ErrorAction SilentlyContinue){throw 'Game running'}
if ($Arm) {
 if(!(Test-IdenticalFile $profile backup/without-trader.lsx) -or !(Test-IdenticalFile $graphics backup/graphics.lsx)){throw 'Settings changed'}
 if((Test-Path $settings) -or !(Test-Path $trial)){throw 'Check settings'}
 if(!(Test-IdenticalFile $pak backup/pre-regalia/Fisherking.pak) -and !(Test-IdenticalFile $pak Fisherking.pak)){throw 'Installed mod changed'}
 Copy-Item $trial $pak -Force
 Copy-Item backup/QASettings.json $settings
 Copy-Item backup/windowed.lsx $graphics -Force
}else{
 if(Test-IdenticalFile $pak $trial){Copy-Item Fisherking.pak $pak -Force}
 if((Test-Path $settings) -and (Test-IdenticalFile $settings backup/QASettings.json)){Remove-Item -LiteralPath $settings}
 Copy-Item backup/graphics.lsx $graphics -Force
}
Get-FileHash $profile,$graphics,$pak|Format-Table Hash
