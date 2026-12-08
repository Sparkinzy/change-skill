# check-rules.ps1 - turn mechanically checkable AGENTS.md rules into a check
# usage: powershell -NoProfile -ExecutionPolicy Bypass -File scripts/check-rules.ps1
# exit 0 = all pass, 1 = violations
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$script:fail = 0
function Fail($m) { $script:fail++; Write-Output ('  FAIL  ' + $m) }
function Ok($m)   { Write-Output ('  ok    ' + $m) }

Write-Output ''
Write-Output '[1] every skill needs SKILL.md with frontmatter (name + description)'
Get-ChildItem (Join-Path $root 'skills') -Directory | Where-Object { $_.Name -notlike '*workspace' } | ForEach-Object {
  $f = Join-Path $_.FullName 'SKILL.md'
  if (-not (Test-Path $f)) { Fail ($_.Name + ': missing SKILL.md'); return }
  $raw = [System.IO.File]::ReadAllText($f)
  $lines = $raw -split "`n"
  $firstLine = $lines[0].Trim()
  $hasName = $lines | Where-Object { $_ -like 'name:*' } | Select-Object -First 1
  $hasDesc = $lines | Where-Object { $_ -like 'description:*' } | Select-Object -First 1
  if ($firstLine -ne '---') { Fail ($_.Name + ': line 1 is not --- (no frontmatter)') }
  elseif (-not $hasName) { Fail ($_.Name + ': frontmatter missing name') }
  elseif (-not $hasDesc) { Fail ($_.Name + ': frontmatter missing description') }
  else { Ok $_.Name }
}

Write-Output ''
Write-Output '[2] frontmatter name must equal the directory name'
$mismatch = 0
Get-ChildItem (Join-Path $root 'skills') -Directory | Where-Object { $_.Name -notlike '*workspace' } | ForEach-Object {
  $raw = [System.IO.File]::ReadAllText((Join-Path $_.FullName 'SKILL.md'))
  $declared = ($raw -split "`n" | Where-Object { $_ -like 'name:*' } | Select-Object -First 1)
  if ($declared) { $declared = $declared.Substring(5).Trim() }
  if ($declared -ne $_.Name) { Fail ($_.Name + ': frontmatter name is ' + $declared); $mismatch++ }
}
if ($mismatch -eq 0) { Ok 'all match' }

Write-Output ''
Write-Output '[3] skill dir names must be lowercase-hyphen'
$bad = 0
Get-ChildItem (Join-Path $root 'skills') -Directory | Where-Object { $_.Name -notlike '*workspace' } | ForEach-Object {
  if ($_.Name -cnotmatch '^[a-z0-9]+(-[a-z0-9]+)*$') { Fail ($_.Name + ': bad dir name'); $bad++ }
}
if ($bad -eq 0) { Ok 'all compliant' }

Write-Output ''
Write-Output '[4] every skill must have a row in evals/ledger.md'
$ledgerRows = @(Get-Content (Join-Path $root 'evals/ledger.md') -Encoding UTF8 | Where-Object { $_.StartsWith('| mu-') })
function LedgerRow($n) {
  $ledgerRows | Where-Object { ($_ -split '\|')[1].Trim() -eq $n } | Select-Object -First 1
}
Get-ChildItem (Join-Path $root 'skills') -Directory | Where-Object { $_.Name -notlike '*workspace' } | ForEach-Object {
  if (-not (LedgerRow $_.Name)) { Fail ($_.Name + ': not in ledger') }
}

Write-Output ''
Write-Output '[5] ledger says has-eval -> evals/ dir must exist'
Get-ChildItem (Join-Path $root 'skills') -Directory | Where-Object { $_.Name -notlike '*workspace' } | ForEach-Object {
  $row = LedgerRow $_.Name
  if ($row) {
    $col = ($row -split '\|')[2].Trim()
    if ($col -eq '有' -and -not (Test-Path (Join-Path $_.FullName 'evals'))) {
      Fail ($_.Name + ': ledger says has-eval, but no evals/ dir')
    }
  }
}

Write-Output ''
Write-Output '[6] every skill named in README flow chain must exist'
$readme = [System.IO.File]::ReadAllText((Join-Path $root 'README.md'))
$chain = [regex]::Match($readme, 'mu-goal .*? mu-ship').Value
if (-not $chain) { Fail 'README flow chain not found' } else {
  [regex]::Matches($chain, 'mu-[a-z-]+') | ForEach-Object {
    if (-not (Test-Path (Join-Path $root ('skills/' + $_.Value + '/SKILL.md')))) { Fail ('flow chain references missing skill: ' + $_.Value) }
  }
  Ok ('flow chain: ' + $chain)
}

Write-Output ''
Write-Output '[7] files referenced by docs must exist'
$refs = @('templates/skill-template.md','templates/adr-template.md','evals/ledger.md','docs/upstream.md','docs/iteration-log.md','scripts/check-rules.ps1')
$missing = 0
$refs | ForEach-Object { if (-not (Test-Path (Join-Path $root $_))) { Fail ('referenced file missing: ' + $_); $missing++ } }
if ($missing -eq 0) { Ok ($refs.Count.ToString() + ' referenced files present') }

Write-Output ''
Write-Output ''
if ($script:fail -gt 0) { Write-Output ('FAILED: ' + $script:fail + ' violation(s)'); exit 1 }
Write-Output 'ALL PASS'
exit 0