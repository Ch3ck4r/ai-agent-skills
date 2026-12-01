# word_check.ps1 - native Word check of a .docx, read-only: nothing is saved.
# Run once for the original (-Tag base)
# and once for the redlined file (-Tag out), then compare with: redline.py textcheck ...
param([Parameter(Mandatory = $true)][string]$Doc, [Parameter(Mandatory = $true)][string]$OutDir, [string]$Tag = 'out')
$ErrorActionPreference = 'Stop'
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$utf8 = [System.Text.UTF8Encoding]::new($false)
$word = $null; $d = $null; $own = $false
try {
    $word = New-Object -ComObject Word.Application
    $own = ($word.Documents.Count -eq 0)
    if (-not $own) { throw 'Word already has documents open. Nothing was touched; close Word or run later.' }
    $word.Visible = $false; $word.DisplayAlerts = 0
    $d = $word.Documents.Open($Doc, $false, $true)
    $rev = $d.Revisions.Count; $com = $d.Comments.Count
    $d.TrackRevisions = $false; $d.Revisions.AcceptAll()
    [System.IO.File]::WriteAllText((Join-Path $OutDir "$Tag.word_accepted.txt"), $d.Content.Text, $utf8)
    $firstFieldError = $d.Fields.Update()
    [System.IO.File]::WriteAllText((Join-Path $OutDir "$Tag.word_fields_updated.txt"), $d.Content.Text, $utf8)
    $pages = $d.ComputeStatistics(2)
    $d.ExportAsFixedFormat((Join-Path $OutDir "$Tag.word_accepted.pdf"), 17)
    $d.Close(0); [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($d); $d = $null
    $d = $word.Documents.Open($Doc, $false, $true)
    $d.TrackRevisions = $false; $d.Revisions.RejectAll()
    [System.IO.File]::WriteAllText((Join-Path $OutDir "$Tag.word_rejected.txt"), $d.Content.Text, $utf8)
    $d.Close(0); [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($d); $d = $null
    $r = @{doc = $Doc; revisions = $rev; comments = $com; acceptedPages = $pages; firstFieldError = $firstFieldError
           savedByWord = $false; time = (Get-Date).ToString('o') }
    $r | ConvertTo-Json | Set-Content -LiteralPath (Join-Path $OutDir "$Tag.word_check.json") -Encoding UTF8
    $r | ConvertTo-Json
} finally {
    if ($null -ne $d) { try { $d.Close(0) } catch {}; [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($d) }
    if ($null -ne $word -and $own) { $word.Quit() }
    if ($null -ne $word) { [void][System.Runtime.InteropServices.Marshal]::FinalReleaseComObject($word) }
}
