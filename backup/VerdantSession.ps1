param([switch]$Arm,[switch]$Watch,[switch]$Clean)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$base="$env:LOCALAPPDATA/Larian Studios/Baldur's Gate 3"
$game="C:/Program Files (x86)/Steam/steamapps/common/Baldurs Gate 3"
$pak="$base/Mods/Fisherking.pak"
$profile="$base/PlayerProfiles/Public/modsettings.lsx"
$graphics="$base/graphicSettings.lsx"
$settings="$game/bin/ScriptExtenderSettings.json"
$run=Get-Content 'backup/verdant-run.txt' -First 1
function Test-IdenticalFile($first,$second){return ((Get-FileHash -LiteralPath $first).Hash -eq (Get-FileHash -LiteralPath $second).Hash)}
if ($Watch){
 $proc=Get-Process -Name bg3_dx11 -ErrorAction SilentlyContinue
 if(!$proc){throw 'No test process'}
 $log="backup/verdant-$($proc.Id).txt"
 'Waiting for test exit'| Set-Content $log
 $proc.WaitForExit()
 Start-Sleep 4
 . "$PSScriptRoot/VerdantSession.ps1" | Out-String | Add-Content $log
 return
}
if(Get-Process bg3,bg3_dx11 -ErrorAction SilentlyContinue){throw 'Game running'}
if ($Arm) {
 if(!(Test-IdenticalFile $profile backup/enabled.lsx) -or !(Test-IdenticalFile $graphics backup/graphics.lsx)){throw 'Settings changed by user'}
 if((Test-Path $settings) -or !(Test-Path "$run/test.pak")){throw 'Review test environment'}
 if(!(Test-IdenticalFile $pak backup/pre-verdant-fix/Fisherking.pak) -and !(Test-IdenticalFile $pak Fisherking.pak) -and !(Test-Path "backup/validated-$((Get-FileHash $pak).Hash).pak")){throw 'Installed mod changed'}
 Copy-Item $pak "backup/validated-$((Get-FileHash $pak).Hash).pak" -Force
 if(!$Clean){
  Copy-Item "$run/test.pak" $pak -Force
  Copy-Item backup/two-mods.lsx $profile -Force
  Copy-Item backup/QASettings.json $settings
 }else{Copy-Item Fisherking.pak $pak -Force}
 Copy-Item backup/windowed.lsx $graphics -Force
}else{
 if(Test-IdenticalFile $pak "$run/test.pak"){Copy-Item Fisherking.pak $pak -Force}
 if((Test-IdenticalFile $profile backup/two-mods.lsx) -or (Test-IdenticalFile $profile backup/original.lsx)){Copy-Item backup/enabled.lsx $profile -Force}
 if((Test-Path $settings) -and (Test-IdenticalFile $settings backup/QASettings.json)){Remove-Item -LiteralPath $settings}
 Copy-Item backup/graphics.lsx $graphics -Force
}
(Get-Item $graphics).LastWriteTime=Get-Date
(Get-Item $profile).LastWriteTime=Get-Date
Get-FileHash $profile,$graphics,$pak|Format-Table Hash
