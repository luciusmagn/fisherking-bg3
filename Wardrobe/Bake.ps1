param([switch]$RebuildTextures,[switch]$Render,[switch]$ConvertOnly)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:DOTNET_ROOT="$PWD/tools/dotnet"
$div="$PWD/tools/Packed/Tools/divine.exe"
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$dir="$PWD/tools/armour/out"
if ($RebuildTextures) { & $py Wardrobe/textiles.py; if($LASTEXITCODE){throw 'DDS error'} }
if(!$ConvertOnly) {
    & $py Wardrobe/model.py
    if($LASTEXITCODE){throw 'Fit error'}
}
if($Render) {
 foreach($flag in @('--rear','--front','--icons')){
  & .\Open-Blender.cmd -b --python-exit-code 1 --python Wardrobe/show.py -- $flag |Select-Object -Last 3
  if ($LASTEXITCODE){ throw 'Preview failed' }
 }
 Copy-Item "$dir/front.png" art/Starter-front.png -Force
 Copy-Item "$dir/back.png" art/Starter-back.png -Force
 & .\Open-Blender.cmd -b "$dir/Court.blend" --python-exit-code 1 --python Wardrobe/Detail.py |Select-Object -Last 4
 if ($LASTEXITCODE){throw 'Detail render failed'}
}
$converted=Get-ChildItem "$dir/game/FK_*.glb" | ForEach-Object -Parallel {
 $tool=$using:div
 $out=Join-Path $using:dir ($_.BaseName+'.GR2')
 & $tool -g bg3 -a convert-model -s $_.FullName -d $out | Out-Null
 if ($LASTEXITCODE -eq 0 -and (Test-Path $out)) {$_.Name}
} -ThrottleLimit 4
if($converted.Count -ne 70) {
 throw "Expected 70 converted models, got $($converted.Count)"
}
"Converted " + $converted.Count + " meshes"
& $py Wardrobe/Cloth.py
if($LASTEXITCODE){throw 'Cloth mapping failed'}
