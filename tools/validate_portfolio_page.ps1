$ErrorActionPreference = 'Stop'
$siteRoot = Split-Path -Parent $PSScriptRoot
$html = Get-Content -LiteralPath (Join-Path $siteRoot 'portfolio/index.html') -Raw -Encoding UTF8
$body = [regex]::Replace($html, '(?s)<!--.*?-->', '')
$main = [regex]::Match($body, '(?s)<main\b[^>]*>(.*?)</main>')
$navigation = [regex]::Match($body, '(?s)<nav\b(?=[^>]*\bclass="(?:[^"<>]*\s)?page-index(?:\s[^"<>]*)?")(?=[^>]*\baria-label="포트폴리오 목차")[^>]*>(.*?)</nav>')
$sections = @('profile', 'skills', 'vpsync', 'vp-shoot', 'rokoko', 'contact')
$slotsBySection = [ordered]@{
    'vpsync' = @('vpsync-overview', 'vpsync-control', 'vpsync-review')
    'vp-shoot' = @('vp-final', 'vp-tracking')
    'rokoko' = @('rokoko-sync')
}
$copyBySection = [ordered]@{
    'vpsync' = '공개 작업 기록'
    'vp-shoot' = '촬영 자료 준비 중'
    'rokoko' = '같은 테이크 비교 영상 준비 중'
}
$banned = @('[후보 있음', '[자료 필요', '[검증 필요', '[범위 확인', '[공개 제외', '[싱크 확인', '쌓고 있습니다', '연결하는 제작 경험', '도전')
$failures = [System.Collections.Generic.List[string]]::new()

if (-not $main.Success) { $failures.Add('Missing main landmark.') }
if (-not $navigation.Success) { $failures.Add('Missing named page index.') }

$sectionMatches = [regex]::Matches($main.Groups[1].Value, '(?s)<section\b[^>]*\bid="([^"<>]+)"[^>]*>(.*?)</section>')
$sectionIds = @($sectionMatches | ForEach-Object { $_.Groups[1].Value })
if (($sectionIds -join ',') -cne ($sections -join ',')) {
    $failures.Add("Expected sections in order: $($sections -join ', ').")
}

$links = [regex]::Matches($navigation.Groups[1].Value, '<a\b[^>]*\bhref="#([^"<>]+)"[^>]*>')
$linkTargets = @($links | ForEach-Object { $_.Groups[1].Value })
if (($linkTargets -join ',') -cne ($sections -join ',')) {
    $failures.Add('Expected one page index link for each section, in order.')
}

if ($body -notmatch '(?s)\.page-index\s*\{[^}]*\bposition\s*:\s*sticky\b') {
    $failures.Add('Missing sticky desktop page index.')
}
if ($body -notmatch '(?s)@media\s*\(\s*max-width\s*:\s*1100px\s*\)\s*\{\s*[^@]*?\.page-index\s*\{[^}]*?\boverflow-x\s*:\s*auto\b') {
    $failures.Add('Missing horizontal page index at the 1100px breakpoint.')
}
if ($body -notmatch '\bnew\s+IntersectionObserver\s*\(') {
    $failures.Add('Missing section observer.')
}

$slotAttributes = [regex]::Matches($body, '\bdata-evidence-slot="([^"<>]+)"')
$slotIds = @($slotAttributes | ForEach-Object { $_.Groups[1].Value })
if ($slotIds.Count -ne 6) { $failures.Add("Expected 6 evidence slots, found $($slotIds.Count).") }

foreach ($sectionId in $slotsBySection.Keys) {
    $section = $sectionMatches | Where-Object { $_.Groups[1].Value -ceq $sectionId } | Select-Object -First 1
    $sectionHtml = if ($section) { $section.Groups[2].Value } else { '' }
    $sectionText = [regex]::Replace($sectionHtml, '<[^>]+>', '')
    if (-not $sectionText.Contains($copyBySection[$sectionId])) {
        $failures.Add("Missing required copy in section '$sectionId'.")
    }

    foreach ($slotId in $slotsBySection[$sectionId]) {
        $figure = [regex]::Match($sectionHtml, ('(?s)<figure\b[^>]*\bdata-evidence-slot="{0}"[^>]*>(.*?)</figure>' -f $slotId))
        if (@($slotIds -ceq $slotId).Count -ne 1 -or -not $figure.Success) {
            $failures.Add("Expected one evidence figure '$slotId' in section '$sectionId'.")
        } elseif ($figure.Groups[1].Value -notmatch '(?s)<figcaption\b[^>]*>\s*[^<\s]') {
            $failures.Add("Missing readable evidence description for '$slotId'.")
        }
    }
}

$bannedMatches = @($banned | Where-Object { $html.Contains($_) })
if ($bannedMatches.Count) { $failures.Add("Banned copy found: $($bannedMatches -join ', ').") }

if ($failures.Count) {
    Write-Output 'FAIL: Portfolio page validation'
    $failures | ForEach-Object { Write-Output "- $_" }
    exit 1
}

Write-Output ("PASS: {0} sections, {1} evidence slots with descriptions, {2} index links, {3} required copy checks, 0 of {4} banned markers or phrases found." -f $sectionIds.Count, $slotIds.Count, $linkTargets.Count, $copyBySection.Count, $banned.Count)
