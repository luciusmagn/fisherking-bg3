param([string]$Game="C:\Program Files (x86)\Steam\steamapps\common\Baldurs Gate 3")
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:DOTNET_ROOT="$PWD/tools/dotnet"
$div="$PWD/tools/Packed/Tools/divine.exe"
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$base="$PWD/tools/armour"
$refs="$base/refs"
if (!(Test-Path "$Game/Data/Models.pak")) { throw "Pass -Game with the installed game's folder." }
if (!(Test-Path "$PWD/tools/Packed/Tools/granny2.dll")) {
    Copy-Item "$PWD/tools/Packed/granny2.dll" "$PWD/tools/Packed/Tools/granny2.dll"
}
if (!(Test-Path "$base/python/scipy")) {
    & $py -m pip install --no-deps --target "$base/python" scipy==1.16.3
    if ($LASTEXITCODE) {throw 'Could not install SciPy locally'}
}
New-Item $refs -ItemType Directory -Force | Out-Null
& $div -g bg3 -a extract-package -s "$Game/Data/Models.pak" -d $refs -x '/(DGB|DWR|GTY|GNO|HFL|HUM)_[MF]S?_NKD_Body_A\.GR2$' --use-regex
if ($LASTEXITCODE) {throw 'Model extraction failed'}
$rigs=Get-ChildItem $refs -Recurse -Filter '*_NKD_Body_A.GR2' | Where-Object { $_.FullName -notmatch '_Creatures' }
if (($rigs.BaseName | Sort-Object -Unique).Count -ne 14) {throw 'Expected 14 player body types'}
foreach ($file in $rigs) {
    $body=$file.Name.Split('_NKD')[0]
    & $div -g bg3 -a convert-model -s $file.FullName -d "$refs/$body.glb" -e flip-uvs
    if ($LASTEXITCODE) {throw "Conversion failed for $body"}
}
# Local fitting references only. None of the head meshes ship with Fisherking.
$measure="$base/measure"
& $div -g bg3 -a extract-package -s "$Game/Data/Models.pak" -d "$measure/additional" -x '/_Anims/[^/]+/[^/]+/Resources/(DGB|DWR|GTY|GNO|HFL|HUM|ELF)_[MF]S?_NKD_Head_[A-Z]\.GR2$' --use-regex
if ($LASTEXITCODE) {throw 'Head extraction failed'}
foreach ($file in Get-ChildItem "$measure/additional" -Recurse -Filter '*_NKD_Head_*.GR2') {
    & $div -g bg3 -a convert-model -s $file.FullName -d "$measure/$($file.BaseName).glb" -e flip-uvs
    if ($LASTEXITCODE) {throw "Head conversion failed for $($file.BaseName)"}
}
