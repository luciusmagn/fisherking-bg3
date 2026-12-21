param([switch]$Restore)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$bg="$env:LOCALAPPDATA/Larian Studios/Baldur's Gate 3"
$path="$bg/PlayerProfiles/Public/modsettings.lsx"
if(Get-Process bg3,bg3_dx11 -ErrorAction SilentlyContinue){throw 'Exit BG3 before switching.'}
$backup="backup/original.lsx"
$hash=(Get-FileHash $backup).Hash
if($hash -ne '23E5B50163242DCA7E61DBBAC8E18AC2E78C9001FCD18125F73699504BEFE3AA'){throw 'Invalid backup'}
$uuid='a4d76e62-b18c-46c1-8bf2-54571171d449'
if($Restore){
    Copy-Item $path "backup/after-test-$(Get-Date -Format yyyyMMddHHmmss).lsx"
    Copy-Item $backup $path -Force
    (Get-Item $path).LastWriteTime=Get-Date
    if((Get-FileHash $path).Hash -ne $hash){throw 'Restore failed'}
    return
}
if((Get-FileHash $path).Hash -ne $hash){throw 'Profile has changed since backup.'}
[xml]$doc=Get-Content backup/native-test.lsx -Raw
$ids=$doc.SelectNodes("//attribute[@id='UUID']") | ForEach-Object value
if(($ids -join ',') -ne "cb555efe-2d9e-131f-8195-a89329d218ea,$uuid"){throw 'Unexpected test profile'}
Copy-Item Fisherking.pak "$bg/Mods/Fisherking.pak" -Force
$fixture=Get-Content backup/native-test.lsx -Raw
[IO.File]::WriteAllText($path,$fixture.Replace('108086391056891905','144115188075855873'))
(Get-Item $path).LastWriteTime=Get-Date
Get-Content $path | Select-String 'id="Name"'

