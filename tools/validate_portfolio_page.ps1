$ErrorActionPreference = 'Stop'
$siteRoot = Split-Path -Parent $PSScriptRoot
$html = Get-Content -LiteralPath (Join-Path $siteRoot 'portfolio/index.html') -Raw -Encoding UTF8
$body = [regex]::Replace($html, '(?s)<!--.*?-->', '')
$failures = [System.Collections.Generic.List[string]]::new()

$expectedSections = @('profile', 'vpsync', 'vp-shoot', 'contact')
$expectedAnchors = @('profile', 'vpsync', 'control', 'review', 'rokoko', 'vp-shoot', 'vp-tracking', 'vp-environment', 'contact')
$expectedDiagrams = @('control', 'rokoko', 'vp-shoot')
$banned = @('id="references"', 'href="#references"', 'youtube-nocookie.com/embed')

if ($body -notmatch '(?s)<main\b[^>]*>.*?</main>') {
    $failures.Add('Missing main landmark.')
}

$navigation = [regex]::Match($body, '(?s)<nav\b(?=[^>]*\bclass="(?:[^"<>]*\s)?page-index(?:\s[^"<>]*)?")[^>]*>(.*?)</nav>')
if (-not $navigation.Success) {
    $failures.Add('Missing named page index.')
}

$sectionIds = @([regex]::Matches($body, '<section\b[^>]*\bid="([^"<>]+)"') | ForEach-Object { $_.Groups[1].Value })
if (($sectionIds -join ',') -cne ($expectedSections -join ',')) {
    $failures.Add("Expected top-level sections in order: $($expectedSections -join ', '). Found: $($sectionIds -join ', ').")
}

$linkTargets = if ($navigation.Success) {
    @([regex]::Matches($navigation.Groups[1].Value, '<a\b[^>]*\bhref="#([^"<>]+)"[^>]*>') | ForEach-Object { $_.Groups[1].Value })
} else { @() }
if (($linkTargets -join ',') -cne ($expectedAnchors -join ',')) {
    $failures.Add("Expected page index anchors in order: $($expectedAnchors -join ', ').")
}

foreach ($anchor in $expectedAnchors) {
    if ($body -notmatch ('\bid="{0}"' -f [regex]::Escape($anchor))) {
        $failures.Add("Missing anchor '#$anchor'.")
    }
}

$diagrams = @([regex]::Matches($body, '<section\b[^>]*\bclass="[^"]*diagram-card[^"]*"[^>]*\bdata-diagram="([^"<>]+)"') | ForEach-Object { $_.Groups[1].Value } | Select-Object -Unique)
if (($diagrams -join ',') -cne ($expectedDiagrams -join ',')) {
    $failures.Add("Expected evidence diagrams: $($expectedDiagrams -join ', ').")
}

$profilePreviewCount = [regex]::Matches($body, '<figure\b[^>]*\bclass="[^"]*profile-preview[^"]*"').Count
if ($profilePreviewCount -ne 3) {
    $failures.Add("Expected 3 profile evidence previews, found $profilePreviewCount.")
}

$summaryCount = [regex]::Matches($body, '\bclass="project-summary"').Count
$scopeCount = [regex]::Matches($body, '\bclass="verification-scope"').Count
if ($summaryCount -ne 2) { $failures.Add("Expected 2 project summaries, found $summaryCount.") }
if ($scopeCount -ne 2) { $failures.Add("Expected 2 verification scope notes, found $scopeCount.") }

if ($body -notmatch '<p\b[^>]*\bclass="roles portfolio-positioning"') {
    $failures.Add('Missing shared implementation-and-verification positioning.')
}
if ($body -notmatch '(?s)@media\(max-width:1100px\)\{.*?\.page-index\{[^}]*overflow-x:auto.*?\.page-index \.index-links\{[^}]*flex-wrap:nowrap') {
    $failures.Add('Missing compact horizontal page index at the 1100px breakpoint.')
}
if ($body -notmatch 'const s=\{card,order,enabled:false,started:false,button,status\}') {
    $failures.Add('Evidence auto-flow must start disabled.')
}

$bannedMatches = @($banned | Where-Object { $html.Contains($_) })
if ($bannedMatches.Count) {
    $failures.Add("Banned copy or markup found: $($bannedMatches -join ', ').")
}

if ($failures.Count) {
    Write-Output 'FAIL: Portfolio page validation'
    $failures | ForEach-Object { Write-Output "- $_" }
    exit 1
}

Write-Output ("PASS: {0} sections, {1} anchors, {2} evidence diagrams, {3} profile previews, {4} project summaries, no references or editorial markers." -f $sectionIds.Count, $linkTargets.Count, $diagrams.Count, $profilePreviewCount, $summaryCount)
