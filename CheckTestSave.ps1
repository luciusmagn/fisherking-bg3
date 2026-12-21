param([string]$Campaign="Fisherking QA",[string]$SaveName='*')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$env:DOTNET_ROOT="$PSScriptRoot/tools/dotnet"
$div="$PSScriptRoot/tools/Packed/Tools/divine.exe"
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
if (!(Test-Path $py)){ $py="python" }
if ($Campaign -notin 'Fisherking QA','Fisherking Test','Fisherking Court'){throw 'Only use the separate Fisherking test campaigns.'}
$saves="$env:LOCALAPPDATA/Larian Studios/Baldur's Gate 3/PlayerProfiles/Public/Savegames/Story"
$save=Get-ChildItem "$saves/$Campaign-*/*.lsv" -File | Where-Object BaseName -like $SaveName | Sort-Object LastWriteTime -Descending | Select-Object -First 1
if(!$save){throw 'No matching test save.'}
$out="$PSScriptRoot/backup/inspection-"+[guid]::NewGuid().ToString()
function Invoke-InspectionStep($action,$source,$target,$name){
    $args=@('-g','bg3','-a',$action,'-s',$source,'-d',$target)
    if ($name){ $args+=@('-x',$name) }
    & $div @args | Out-Null
    if ($LASTEXITCODE){throw "Could not read $name"}
}
foreach ($file in 'SaveInfo.json','meta.lsf','Globals.lsf'){
    Invoke-InspectionStep extract-package $save.FullName $out $file
}
foreach ($file in 'meta','Globals'){
    Invoke-InspectionStep convert-resource "$out/$file.lsf" "$out/$file.lsx"
}
& $py ReadTestSave.py $out
if ($LASTEXITCODE){throw 'Unexpected save contents.'}
