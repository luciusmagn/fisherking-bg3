param([switch]$Accessories,[switch]$Boots,[switch]$Body,[switch]$Preview,[string[]]$Collections=@('Road','War','Court'))
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot -Parent)
foreach($collection in $Collections){
    $flags=@()
    if($Accessories){$flags+='--icons'}
    if($Body){$flags+='--body'}
    if($Boots){$flags+='--boots'}
    if($Preview){$flags+='--front';$flags+='--rear'}
    foreach($flag in $flags){
        $options=@('--sets',"--$collection",$flag)
        if($flag -in '--body','--boots'){$options+='--icons'}
        & .\Open-Blender.cmd -b -t 7 --python-exit-code 1 --python Wardrobe/show.py -- @options |Select-Object -Last 12
        if($LASTEXITCODE){throw "Render $collection $flag failed"}
    }
    if($Preview){foreach($view in 'front','back'){Copy-Item "tools/armour/out/$collection-$view.png" "art/$collection-$view.png" -Force}}
}
