Param(
    [string]$Source = 'reference/eba_normal__fullplaythrough.mp4',
    [string]$OutputDir = 'analysis_out/chapters'
)
$chapters = @(
    @{index='01'; name='walkie_talkie_man'; start='00:00:34'; end='00:06:04'},
    @{index='02'; name='i_was_born_to_love_you'; start='00:06:04'; end='00:11:48'},
    @{index='03'; name='sk8er_boi'; start='00:11:48'; end='00:17:16'},
    @{index='04'; name='makes_no_difference'; start='00:17:16'; end='00:22:45'},
    @{index='05'; name='rock_this_town'; start='00:22:45'; end='00:28:10'},
    @{index='06'; name='highway_star'; start='00:28:10'; end='00:33:38'},
    @{index='07'; name='september'; start='00:33:38'; end='00:39:19'},
    @{index='08'; name='ymca'; start='00:39:19'; end='00:44:35'},
    @{index='09'; name='believe_bonus'; start='00:44:35'; end='00:50:02'},
    @{index='10'; name='canned_heat'; start='00:50:02'; end='00:55:12'},
    @{index='11'; name='material_girl'; start='00:55:12'; end='01:00:28'},
    @{index='12'; name='la_la'; start='01:00:28'; end='01:06:00'},
    @{index='13'; name='youre_the_inspiration'; start='01:06:00'; end='01:12:53'},
    @{index='14'; name='lets_dance'; start='01:12:53'; end='01:18:05'},
    @{index='15'; name='the_anthem'; start='01:18:05'; end='01:23:26'},
    @{index='16'; name='without_a_fight'; start='01:23:26'; end='01:29:56'},
    @{index='17'; name='jumpin_jack_flash'; start='01:29:56'; end='01:42:31'}
)

if (-not (Test-Path $OutputDir)) {
    New-Item -ItemType Directory -Force -Path $OutputDir | Out-Null
}

foreach ($c in $chapters) {
    $outputFile = Join-Path $OutputDir ('{0}_{1}.mp4' -f $c.index, $c.name)
    if (Test-Path $outputFile) {
        Remove-Item $outputFile
    }
    Write-Host ('[split] {0} {1}' -f $c.index, $c.name)
    ffmpeg -hide_banner -loglevel error -y -ss $c.start -to $c.end -i $Source -c copy $outputFile
}
