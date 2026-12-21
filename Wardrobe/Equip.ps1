param([switch]$Render,[switch]$ConvertOnly,[switch]$RenderOnly)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
$env:OPENBLAS_NUM_THREADS=1
$env:DOTNET_ROOT="$PWD/tools/dotnet"
$div="$PWD/tools/Packed/Tools/divine.exe"
$py="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe"
$dir="$PWD/tools/armour/out"
if(!$ConvertOnly -and !$RenderOnly) {
    & $py Wardrobe/Equipment.py
    if($LASTEXITCODE){throw 'Fitting failed'}
    & $py Wardrobe/Outward.py Ferryman Murmur Ranks Coppicer Watch
    if($LASTEXITCODE){throw 'Turning panels failed'}
    & $py Wardrobe/Reweave.py Ferryman Murmur Ranks Coppicer Watch --meshes
    if($LASTEXITCODE){throw 'Sheet layout failed'}
}
if(!$RenderOnly) {
    $finished=Get-ChildItem "$dir/equipment/FK_*.glb" | ForEach-Object -Parallel {
        $tool=$using:div
        $target=Join-Path $using:dir ('equipment/'+$_.BaseName+'.GR2')
        & $tool -g bg3 -a convert-model -s $_.FullName -d $target | Out-Null
        if ($LASTEXITCODE -eq 0 -and (Test-Path $target)) {$_.Name}
    } -ThrottleLimit 5
    if($finished.Count -ne 210){throw "Expected 210 extra equipment models, got $($finished.Count)"}
    'Converted 210 equipment models'
}
if($Render -or $RenderOnly){
    foreach($flag in @('--icons','--rear','--front')){
        & .\Open-Blender.cmd -b --python-exit-code 1 --python Wardrobe/show.py -- --sets $flag |Select-Object -Last 5
        if ($LASTEXITCODE){ throw 'Could not render sets' }
    }
    foreach($view in 'front','back'){Copy-Item "$dir/Set-$view.png" "art/Set-$view.png" -Force}
}
