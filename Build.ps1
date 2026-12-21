$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$env:DOTNET_ROOT="$PSScriptRoot/tools/dotnet"
$div="$PSScriptRoot/tools/Packed/Tools/divine.exe"
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
if (!(Test-Path $py)){ $py="python" }
function Invoke-DivineTask($action,$source,$target) {
    & $div -g bg3 -a $action -s $source -d $target
    if($LASTEXITCODE){throw "Divine failed: $action"}
}
$stage="$PSScriptRoot/build/"+[guid]::NewGuid().ToString()
& $py forge.py "$stage/PAK"
if($LASTEXITCODE){throw "Generator failed"}
$module=Get-ChildItem "$stage/PAK/Mods" -Directory -Filter "Fisherking_*"
$templates="$stage/PAK/Public/$($module.Name)/RootTemplates"
[void][System.IO.Directory]::CreateDirectory($templates)
Invoke-DivineTask convert-resource "$stage/steward.lsx" "$templates/FK_Royal_Attendant.lsf"
Invoke-DivineTask convert-resource "$templates/FK_Royal_Attendant.lsf" "$stage/stewardCheck.lsx"
Invoke-DivineTask convert-resource "$stage/metadata.lsx" "$($module.FullName)/GUI/metadata.lsf"
Invoke-DivineTask convert-resource "$stage/outfits.lsx" "$templates/FK_StarterArmour.lsf"
Invoke-DivineTask convert-resource "$templates/FK_StarterArmour.lsf" "$stage/outfitsCheck.lsx"
$wardrobe="$stage/PAK/Public/$($module.Name)/Content/[PAK]_Court"
[void][System.IO.Directory]::CreateDirectory($wardrobe)
Invoke-DivineTask convert-resource "$stage/wardrobe.lsx" "$wardrobe/_merged.lsf"
Invoke-DivineTask convert-resource "$wardrobe/_merged.lsf" "$stage/wardrobeCheck.lsx"
$bankFolder="$stage/PAK/Public/$($module.Name)/Content/[PAK]_Fisherking"
[void][System.IO.Directory]::CreateDirectory($bankFolder)
$bankId=([xml](Get-Content "$stage/bank.lsx" -Raw)).SelectSingleNode("//attribute[@id='ID']").value
Invoke-DivineTask convert-resource "$stage/bank.lsx" "$bankFolder/$bankId.lsf"
Invoke-DivineTask convert-resource "$bankFolder/$bankId.lsf" "$stage/bankCheck.lsx"
Invoke-DivineTask convert-loca "$stage/Fisherking.xml" "$stage/PAK/Localization/English/Fisherking.loca"
Invoke-DivineTask create-package "$stage/PAK" "$stage/Fisherking.pak"
Invoke-DivineTask extract-package "$stage/Fisherking.pak" "$stage/check"
foreach ($item in Get-ChildItem "$stage/PAK" -File -Recurse) {
    $out=$item.FullName.Replace("\PAK\","\check\")
    if((Get-FileHash -LiteralPath $item.FullName).Hash -ne (Get-FileHash -LiteralPath $out).Hash){throw $item.Name}
    if($item.Extension -eq '.lsx'){ $null=[xml](Get-Content -LiteralPath $out -Raw) }
}
Invoke-DivineTask convert-loca "$stage/check/Localization/English/Fisherking.loca" "$stage/strings.xml"
$strings=([xml](Get-Content "$stage/strings.xml" -Raw)).contentList.content
$originalStrings=([xml](Get-Content "$stage/Fisherking.xml" -Raw)).contentList.content
if($strings.Count -ne $originalStrings.Count){throw 'Missing strings'}
$byId=@{}
foreach ($line in $strings) { $byId.Add($line.contentuid,$line) }
foreach ($line in $originalStrings) {
    $match=$byId[$line.contentuid]
    if ($match.InnerText -cne $line.InnerText) {throw "Translation mismatch $($line.contentuid)"}
}
if (Test-Path "tools/Shared/Public/Shared/Stats/Generated/Structure/Modifiers.txt") {
    & $py Verify.py "$stage/check"
    if ($LASTEXITCODE) {throw 'Failed game data or playtest checks'}
} else {
    Write-Warning 'Shared data unavailable. Skipped game-reference checks.'
}
Copy-Item "$stage/Fisherking.pak" "$PSScriptRoot/Fisherking.pak" -Force
Copy-Item "$stage/verified-voice.json" "$PSScriptRoot/evidence/dialogue.json" -Force
& $py Dialogue/Guide.py
if($LASTEXITCODE){throw 'Dialogue index failed'}
& $py Guide.py
if($LASTEXITCODE){throw 'Guide generation failed'}
& $py Lookbook.py
if($LASTEXITCODE){throw 'Armour guide generation failed'}
if(Get-Command node -ErrorAction SilentlyContinue) {
    & node TestGuide.js
    if($LASTEXITCODE){throw 'Guide checks failed'}
    & node TestLookbook.js
    if($LASTEXITCODE){throw 'Armour guide checks failed'}
}
Get-FileHash Fisherking.pak
