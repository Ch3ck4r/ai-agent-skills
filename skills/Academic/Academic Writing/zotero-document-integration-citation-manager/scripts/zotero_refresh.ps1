# zotero_refresh.ps1 - native Zotero refresh of an isolated COPY, confirmed by an observable bibliography change.
# Saves only the copy and refuses files outside -CopyFolder.
# Probe: put one library work into the copy (or take one out), pass its title as -ProbeTitle (with -ExpectAbsent
# when it was taken out); the refresh counts only if the bibliography changes accordingly.
param([Parameter(Mandatory = $true)][string]$DocumentPath, [Parameter(Mandatory = $true)][string]$CopyFolder,
      [Parameter(Mandatory = $true)][string]$ReportPath, [string]$ProbeTitle = '', [switch]$ExpectAbsent,
      [string]$ZoteroDotm = 'C:\Program Files\Zotero\integration\word-for-windows\Zotero.dotm',
      [int]$TimeoutSeconds = 60)
$ErrorActionPreference = 'Stop'
$resolved = (Resolve-Path -LiteralPath $DocumentPath).Path
$root = (Resolve-Path -LiteralPath $CopyFolder).Path.TrimEnd('\') + '\'
if (-not $resolved.StartsWith($root, [StringComparison]::OrdinalIgnoreCase)) {
    throw 'Refused: the document is not inside -CopyFolder. Refresh only isolated copies.' }
$app = $null; $doc = $null; $own = $false
function Get-Bibliography($d) {
    foreach ($f in $d.Fields) { if ($f.Code.Text -like '*ZOTERO_BIBL*') { return [string]$f.Result.Text } }
    throw 'No native Zotero bibliography field'
}
try {
    $app = New-Object -ComObject Word.Application
    $own = ($app.Documents.Count -eq 0)
    if (-not $own) { throw 'Word already has documents open. Nothing was touched; close Word or run later.' }
    $app.Visible = $false; $app.DisplayAlerts = 0
    $doc = $app.Documents.Open($resolved, $false, $false, $false)
    if ($doc.FullName -ne $resolved) { throw ('Unexpected document: ' + $doc.FullName) }
    $doc.Activate()
    $priorTrack = $doc.TrackRevisions
    $beforeBib = Get-Bibliography $doc
    $beforeRevisions = $doc.Revisions.Count; $beforeComments = $doc.Comments.Count
    $doc.TrackRevisions = $false
    if (@($app.AddIns | Where-Object { $_.Name -eq 'Zotero.dotm' -and $_.Installed }).Count -eq 0) {
        $null = $app.AddIns.Add($ZoteroDotm, $true) }
    $expectPresent = -not $ExpectAbsent
    if ($ProbeTitle -ne '' -and ($beforeBib.Contains($ProbeTitle) -eq $expectPresent)) {
        throw 'Probe has no observable before/after change to test.' }
    $app.Run('Zotero.ZoteroRefresh')
    $confirmed = 'not probed'
    if ($ProbeTitle -ne '') {
        $confirmed = $false; $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
        do {
            Start-Sleep -Milliseconds 1200
            if ((Get-Bibliography $doc).Contains($ProbeTitle) -eq $expectPresent) { $confirmed = $true; break }
        } while ((Get-Date) -lt $deadline)
        if (-not $confirmed) { throw 'Native refresh did not produce the expected bibliography change.' }
    } else { Start-Sleep -Seconds 10 }
    Start-Sleep -Seconds 5
    $afterBib = Get-Bibliography $doc
    $doc.TrackRevisions = $priorTrack
    $doc.Save()
    $rows = @()
    foreach ($f in $doc.Fields) {
        $code = $f.Code.Text
        if ($code -match 'ZOTERO_ITEM|ZOTERO_BIBL') { $rows += [pscustomobject]@{ Code = $code; Text = $f.Result.Text; Locked = $f.Locked } } }
    [pscustomobject]@{ Document = $resolved; Macro = 'Zotero.ZoteroRefresh'; Probe = $ProbeTitle
        ObservableChangeConfirmed = $confirmed; BibliographyChanged = ($afterBib -ne $beforeBib)
        BeforeRevisions = $beforeRevisions; AfterRevisions = $doc.Revisions.Count; BeforeComments = $beforeComments
        AfterComments = $doc.Comments.Count; TrackRevisionsRestored = $doc.TrackRevisions; Saved = $doc.Saved
        Fields = $rows } | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $ReportPath -Encoding utf8
    Write-Output ('Refresh finished; probe: ' + $confirmed)
} finally {
    if ($null -ne $doc) { $doc.Close([ref]0) }
    if ($null -ne $app -and $own) { $app.Quit([ref]0) }
}
