$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$bg="$env:LOCALAPPDATA/Larian Studios/Baldur's Gate 3"
if(Get-Process bg3,bg3_dx11 -ErrorAction SilentlyContinue){throw 'Exit the test session first.'}
if((Get-FileHash backup/graphics.lsx).Hash -ne '73B8E77E17798FB21F78ECAC586D7FE769518A89B19C06768A0BCFDB59E067F0'){throw 'Graphics backup changed.'}
[xml]$current=Get-Content "$bg/PlayerProfiles/Public/modsettings.lsx" -Raw
$names=$current.SelectNodes("//attribute[@id='Name']") | ForEach-Object value
$names=$names | Where-Object {$_ -ne 'UnlockLevelCurve - Level 13-20 | Patch 8'}
if(($names -join ',') -notin 'GustavX','GustavX,Fisherking','GustavX,Fisherking,FisherkingCheck','GustavX,FisherkingCheck,Fisherking','GustavX,FisherkingCheck'){throw 'Not a Fisherking test profile. Check before restoring.'}
if(Test-Path "$bg/Mods/FisherkingCheck.pak"){
    if((Get-FileHash "$bg/Mods/FisherkingCheck.pak").Hash -ne (Get-FileHash backup/FisherkingCheck.pak).Hash){throw 'Unknown test add-on.'}
    Move-Item -LiteralPath "$bg/Mods/FisherkingCheck.pak" -Destination "backup/check-$(Get-Date -Format yyyyMMddHHmmss).pak"
}
./TestProfile.ps1 -Restore
Copy-Item backup/graphics.lsx "$bg/graphicSettings.lsx" -Force
Get-FileHash "$bg/PlayerProfiles/Public/modsettings.lsx","$bg/graphicSettings.lsx" | Select-Object Hash
