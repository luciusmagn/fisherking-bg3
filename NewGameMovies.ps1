param([Parameter(Mandatory)][ValidateSet("Skip","Restore")][string]$Mode,
      [string]$GamePath="C:\Program Files (x86)\Steam\steamapps\common\Baldurs Gate 3")
$ErrorActionPreference='Stop'
if(Get-Process bg3,bg3_dx11 -ErrorAction SilentlyContinue){throw 'Exit BG3 before changing movie overrides.'}
$data=(Resolve-Path -LiteralPath (Join-Path $GamePath 'Data')).Path
if(!(Test-Path -LiteralPath "$data\Gustav_Video.pak" -PathType Leaf)){throw 'Missing the BG3 video archive.'}
$source=Join-Path $PSScriptRoot 'backup\Movies-295-1.1\Splash Screen and New Game Videos Be Gone\Data'
$digest='BC309D889078F1581FB326943F57E6FF62083B5AF254B15F4AACAA5CE786ADF6'
$relative=@('Mods\Gustav\Localization\English\Video\GUS_CGI01_Part1.bk2',
            'Mods\Gustav\Localization\English\Video\GUS_CGI01_Part2.bk2',
            'Video\Splash_Logo_Larian.bk2')
$files=$relative | ForEach-Object {Join-Path $data $_}
$record=Join-Path $PSScriptRoot 'backup\new-game-movies.json'
if($Mode -eq 'Skip'){
    if(Test-Path -LiteralPath $record){throw 'Overrides already recorded. Use Restore before installing again.'}
    foreach($path in $files){if(Test-Path -LiteralPath $path){throw "Existing override at $path. No changes made."}}
    foreach($name in $relative){
        if((Get-FileHash -LiteralPath (Join-Path $source $name)).Hash -ne $digest){throw "Unexpected v1.1 source file $name."}
    }
    [void][IO.Directory]::CreateDirectory((Split-Path $record -Parent))
    $created=@()
    try {
        foreach($name in $relative){
            $path=Join-Path $data $name
            [void][IO.Directory]::CreateDirectory((Split-Path $path -Parent))
            [IO.File]::Copy((Join-Path $source $name),$path,$false)
            $item=Get-Item -LiteralPath $path
            $created+=@{Path=$item.FullName;Created=$item.CreationTimeUtc.Ticks}
            if((Get-FileHash -LiteralPath $path).Hash -ne $digest){throw "Failed to verify $name."}
        }
        ConvertTo-Json -InputObject $created | Set-Content -LiteralPath $record -Encoding UTF8
    } catch {
        foreach($entry in $created){
            $item=Get-Item -LiteralPath $entry.Path -ErrorAction SilentlyContinue
            if($item -and $item.CreationTimeUtc.Ticks -eq $entry.Created -and (Get-FileHash -LiteralPath $entry.Path).Hash -eq $digest){Remove-Item -LiteralPath $entry.Path}
        }
        throw
    }
    'Installed Splash Screen and New Game Videos Be Gone v1.1. All three files verified.'
} else {
    if(!(Test-Path -LiteralPath $record)){throw 'No movie overrides are recorded.'}
    $saved=Get-Content -LiteralPath $record -Raw | ConvertFrom-Json
    foreach($path in $files){
        if(!(Test-Path -LiteralPath $path)){continue}
        $item=Get-Item -LiteralPath $path
        $entry=@($saved|Where-Object Path -eq $item.FullName)
        if($item.PSIsContainer -or $entry.Count -ne 1 -or $entry[0].Created -ne $item.CreationTimeUtc.Ticks -or (Get-FileHash -LiteralPath $path).Hash -ne $digest){throw "Changed override at $path. No changes made."}
    }
    foreach($path in $files){if(Test-Path -LiteralPath $path){Remove-Item -LiteralPath $path}}
    Remove-Item -LiteralPath $record
    'Removed the splash and new-game video overrides. The original game archives are unchanged.'
}
