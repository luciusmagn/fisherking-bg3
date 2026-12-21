param([switch]$TopsOnly,[switch]$Starters,[switch]$Regalia,[ValidateSet('Court','Road','War')][string]$Only)
Set-Location (Split-Path $PSScriptRoot -Parent)
$ErrorActionPreference='Stop'
function Invoke-FitPreview([string[]]$options){
& .\Open-Blender.cmd -b -t 6 --python-exit-code 1 --python Wardrobe/show.py -- @options --cycles-device OPTIX
if($LASTEXITCODE){throw "Preview failed $options"}
}
foreach($collection in 'Set','Court','War','Road'){
 if($Only -and $collection -ne $Only){continue}
 if($Regalia -and $collection -eq 'Set'){continue}
 if($Starters -and $collection -ne 'Set'){continue}
 $modes=if($collection -eq 'Set'){@('--icons')}else{@('--body','--icons',"--$collection",'--sets')}
 Invoke-FitPreview $modes
 $extra=if($collection -eq 'Set'){@('--sets','--icons')}else{@('--sets','--icons',"--$collection")}
 if(!$TopsOnly){Invoke-FitPreview $extra}
}
foreach($collection in 'Starter','Set','Road','War','Court'){
 if($Only -and $collection -ne $Only){continue}
 if($Regalia -and $collection -in 'Set','Starter'){continue}
 if($Starters -and $collection -notin 'Starter','Set'){continue}
 $params=if($collection -eq 'Starter'){@()}elseif($collection -eq 'Set'){@('--sets')}else{@('--sets',"--$collection")}
 foreach($side in 'front','rear'){
    Invoke-FitPreview (@("--$side")+$params)
    $v=if($side -eq 'front'){'front'}else{'back'}
    $file=if($collection -eq 'Starter'){"$v.png"}else{"$collection-$v.png"}
    Copy-Item -LiteralPath "tools/armour/out/$file" -Destination "art/$collection-$v.png" -Force
 }
 if($collection -in 'Road','Court','War'){
    & .\Open-Blender.cmd -b "tools/armour/out/${collection}s.blend" -t 6 --python-exit-code 1 --python Wardrobe/Portraits.py -- --cycles-device OPTIX
    if($LASTEXITCODE){throw "Portraits failed $collection"}
 }
}
if($Regalia -or $Only){exit 0}
& .\Open-Blender.cmd -b tools/armour/out/Court.blend -t 6 --python-exit-code 1 --python Wardrobe/Detail.py -- --cycles-device OPTIX
if($LASTEXITCODE){throw 'Details failed'}
& .\Open-Blender.cmd -b tools/armour/out/Sets.blend -t 6 --python-exit-code 1 --python Wardrobe/Closeup.py -- --cycles-device OPTIX
if($LASTEXITCODE){throw 'Close-ups failed'}
