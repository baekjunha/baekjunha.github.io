param([Parameter(Mandatory=$true)][string]$FFmpeg)
$ErrorActionPreference = 'Stop'
$repo = Split-Path $PSScriptRoot -Parent
$html = Get-Content -Raw (Join-Path $repo 'portfolio/index.html')
# Keep conversion reproducible after the page has switched to video elements.
$names = [regex]::Matches($html, 'media/([^"/]+)\.(?:gif|webm)') | ForEach-Object { $_.Groups[1].Value } | Sort-Object -Unique
foreach ($name in $names) {
    $inputFile = Join-Path $repo "portfolio/media/$name.gif"
    $outputBase = Join-Path $repo "portfolio/media/$name"
    # Preserve source dimensions (padding odd sizes for 4:2:0) and the old 1.3x playback speed.
    $filter = 'setpts=PTS/1.3,pad=ceil(iw/2)*2:ceil(ih/2)*2,setsar=1,fps=24'
    & $FFmpeg -hide_banner -loglevel error -nostdin -y -ignore_loop 1 -i $inputFile -an -vf $filter -c:v libx264 -preset slow -crf 23 -pix_fmt yuv420p -movflags +faststart "$outputBase.mp4"
    if ($LASTEXITCODE -ne 0) { throw "MP4 conversion failed: $name" }
    & $FFmpeg -hide_banner -loglevel error -nostdin -y -ignore_loop 1 -i $inputFile -an -vf $filter -c:v libvpx-vp9 -b:v 0 -crf 32 -row-mt 1 -cpu-used 3 -pix_fmt yuv420p "$outputBase.webm"
    if ($LASTEXITCODE -ne 0) { throw "WebM conversion failed: $name" }
    $gifBytes = (Get-Item -LiteralPath $inputFile).Length
    $mp4Bytes = (Get-Item -LiteralPath "$outputBase.mp4").Length
    $webmBytes = (Get-Item -LiteralPath "$outputBase.webm").Length
    Write-Output "$name GIF=$gifBytes MP4=$mp4Bytes WebM=$webmBytes"
}
