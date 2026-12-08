<#
.SYNOPSIS
  Read and write storyboard.xlsx through Excel, keeping its formulas, drop-downs and formats.

.DESCRIPTION
  Actions
    read   Print the rows of a sheet as JSON.
           -Sheet <name> [-Columns "A,B"] [-Where "Column=Value"] [-OutFile <path>]
    add    Append one row to Intake or Stories from a JSON file (keys are column headers).
           -JsonPath <file> [-Sheet <name>]   (the file may carry "_sheet" instead)
    set    Change one cell of one row.
           -Sheet <name> -Id <row id> -Column <header> -Value <text> [-Reconfirm]
    check  Recalculate and report counts and faults. Exit code 3 if a fault is found.
    export Write each sheet as a CSV file into the storyboard folder beside the workbook.
           [-OutDir <folder>] [-ForceOverwrite]   UTF-8, LF line ends, formulas as their values.
           The workbook is not changed. The CSV files are the record (ADR-0015): export refuses to
           overwrite an existing storyboard folder unless -ForceOverwrite is given.

  The workbook itself is never committed. The CSV export is what the repository holds.

  Guards (these are the state machine of .claude/state.md, enforced in code)
    - Writes are refused while the workbook is open in Excel. Nothing is changed.
    - "Confirmed by owner" and "Owner rank" belong to the owner. This script never sets them.
    - A story's status may only move along the allowed transitions.
      Draft -> In sprint needs Ready check = Ready, which needs the owner's confirmation.
    - Changing the contract of a confirmed story needs -Reconfirm, which clears the confirmation.
      Once a story has left Draft its contract is fixed.
    - Values must come from the drop-down lists. IDs that are cited must exist.
    - An intake record speaks as a persona from the Personas sheet. An emulated record
      (Channel = Emulated) must name its basis in the docs.

  Requires Excel on this machine. Windows PowerShell 5.1 or later. ASCII only in this file.
#>
param(
  [Parameter(Mandatory = $true)][ValidateSet('read', 'add', 'set', 'check', 'export')][string]$Action,
  [string]$Path,
  [string]$Sheet,
  [string]$Id,
  [string]$Column,
  [string]$Value,
  [string]$JsonPath,
  [string]$Columns,
  [string]$Where,
  [string]$OutFile,
  [string]$OutDir,
  [switch]$Reconfirm,
  [switch]$ForceOverwrite
)

$ErrorActionPreference = 'Stop'
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }

if (-not $Path) {
  $root = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..\..')).Path
  $Path = Join-Path $root 'storyboard.xlsx'
}
if (-not (Test-Path -LiteralPath $Path)) { Write-Output "ERROR: workbook not found: $Path"; exit 1 }
$Path = (Resolve-Path -LiteralPath $Path).Path

# ---- rules ------------------------------------------------------------------

$AC = 'Acceptance criteria (Given / When / Then)'
$UserWords = "Input (in the user's words)"
$Basis = 'Basis and notes'
$OwnerOnly = @{ 'Stories' = @('Confirmed by owner'); 'Epics' = @('Owner rank') }
$FormulaCols = @{
  'Stories' = @('Epic', 'Ready check')
  'Intake'  = @('Stories citing this')
  'Epics'   = @('Stories', 'Confirmed', 'Ready', 'Done', '% done')
}
$Contract = @('Epic ID', 'Title', 'As a', 'I want', 'So that', $AC, 'Risk tier')
$Required = @{
  'Stories' = @('Epic ID', 'Title', 'As a', 'I want', 'So that', $AC, 'Phase', 'Type', 'Risk tier', 'Source intake')
  'Intake'  = @('From', 'Channel', $UserWords, 'Type', 'Disposition')
}
# header -> column header on the Lists sheet
$ListFor = @{
  'Stories' = @{ 'Status' = 'Status'; 'Risk tier' = 'Risk tier'; 'Type' = 'Type'; 'Phase' = 'Phase'; 'Size' = 'Size' }
  'Intake'  = @{ 'Type' = 'Intake type'; 'Disposition' = 'Disposition' }
  'Epics'   = @{ }
}
$Allowed = @{
  'Draft'       = @('In sprint', 'Parked', 'Rejected')
  'In sprint'   = @('In progress', 'Draft', 'Parked')
  'In progress' = @('In review', 'In sprint', 'Parked')
  'In review'   = @('In progress', 'Done')
  'Parked'      = @('Draft')
  'Done'        = @()
  'Rejected'    = @()
}

# ---- helpers ----------------------------------------------------------------

function Test-Locked([string]$p) {
  try { $fs = [System.IO.File]::Open($p, 'Open', 'ReadWrite', 'None'); $fs.Close(); return $false }
  catch { return $true }
}

function Get-Text($v) {
  if ($null -eq $v) { return '' }
  return [string]$v
}

function Get-HeaderMap($ws) {
  $map = [ordered]@{}
  $c = 1
  while ($true) {
    $v = Get-Text $ws.Cells.Item(1, $c).Value2
    if ($v -eq '') { break }
    $map[$v] = $c
    $c++
  }
  return $map
}

function Get-LastRow($ws) {
  $r = 1
  while ((Get-Text $ws.Cells.Item($r + 1, 1).Value2) -ne '') { $r++ }
  return $r
}

function Get-ColumnValues($ws, [int]$col) {
  $out = New-Object System.Collections.Generic.List[string]
  $last = Get-LastRow $ws
  for ($r = 2; $r -le $last; $r++) { $out.Add((Get-Text $ws.Cells.Item($r, $col).Value2)) }
  return , $out
}

function Get-ListValues($wb, [string]$listHeader) {
  $ws = $wb.Worksheets.Item('Lists')
  $h = Get-HeaderMap $ws
  if (-not $h.Contains($listHeader)) { throw "Lists sheet has no column '$listHeader'." }
  $col = $h[$listHeader]
  $out = New-Object System.Collections.Generic.List[string]
  $r = 2
  while ((Get-Text $ws.Cells.Item($r, $col).Value2) -ne '') { $out.Add((Get-Text $ws.Cells.Item($r, $col).Value2)); $r++ }
  return , $out
}

function Get-Ids($wb, [string]$sheetName) {
  return , (Get-ColumnValues $wb.Worksheets.Item($sheetName) 1)
}

function Find-Row($ws, [string]$rowId) {
  $last = Get-LastRow $ws
  for ($r = 2; $r -le $last; $r++) {
    if ((Get-Text $ws.Cells.Item($r, 1).Value2) -eq $rowId) { return $r }
  }
  return 0
}

function Assert-Writable([string]$sheetName, [string]$header) {
  if ($OwnerOnly.ContainsKey($sheetName) -and ($OwnerOnly[$sheetName] -contains $header)) {
    throw "'$header' belongs to the owner. Ask the owner to set it in Excel."
  }
  if ($FormulaCols.ContainsKey($sheetName) -and ($FormulaCols[$sheetName] -contains $header)) {
    throw "'$header' is a formula. It is not typed."
  }
}

function Assert-Value($wb, [string]$sheetName, [string]$header, [string]$text) {
  if ($text -match '^[=+\-@]') { throw "A value may not start with = + - or @ ('$header')." }
  if ($text -eq '') { return }
  if ($ListFor[$sheetName].ContainsKey($header)) {
    $list = Get-ListValues $wb $ListFor[$sheetName][$header]
    if (-not ($list -ccontains $text)) { throw "'$text' is not allowed in '$header'. Allowed: $($list -join ', ')." }
  }
  if ($sheetName -eq 'Intake' -and $header -eq 'From') {
    $ok = $false
    foreach ($p in (Get-Ids $wb 'Personas')) { if ($text -ceq $p -or $text.StartsWith($p + ' (')) { $ok = $true } }
    if (-not $ok) { throw "'From' must start with a persona from the Personas sheet, for example 'Retail reader (India)'." }
  }
  if ($sheetName -eq 'Stories') {
    if ($header -eq 'As a') {
      $personas = Get-Ids $wb 'Personas'
      if (-not ($personas -ccontains $text)) { throw "Unknown persona '$text'. Known: $($personas -join ', ')." }
    }
    if ($header -eq 'Epic ID') {
      if (-not ((Get-Ids $wb 'Epics') -ccontains $text)) { throw "Unknown epic '$text'." }
    }
    if ($header -eq 'Source intake') {
      $known = Get-Ids $wb 'Intake'
      $cited = [regex]::Matches($text, 'IN-\d+') | ForEach-Object { $_.Value }
      if (-not $cited) { throw "'Source intake' must cite at least one intake ID (IN-nnn)." }
      foreach ($c in $cited) { if (-not ($known -ccontains $c)) { throw "Intake record $c does not exist." } }
    }
    if ($header -eq 'Depends on') {
      $known = Get-Ids $wb 'Stories'
      foreach ($c in ([regex]::Matches($text, '(?:ST|DL)-\d+') | ForEach-Object { $_.Value })) {
        if (-not ($known -ccontains $c)) { throw "Story $c in 'Depends on' does not exist." }
      }
    }
  }
}

function Set-Value2($cell, $value) {
  # Reflection call. The PowerShell COM binder remembers the first value type it sees
  # for Value2 and then refuses a different one (text, then a date number).
  [void]$cell.GetType().InvokeMember('Value2', [System.Reflection.BindingFlags]::SetProperty, $null, $cell, @($value))
}

function Set-CellValue($ws, [int]$row, [int]$col, [string]$header, [string]$text) {
  $cell = $ws.Cells.Item($row, $col)
  if ($text -eq '') { $cell.ClearContents() | Out-Null; return }
  if ($header -eq 'Date') {
    Set-Value2 $cell (([DateTime]::ParseExact($text, 'yyyy-MM-dd', [Globalization.CultureInfo]::InvariantCulture)).ToOADate())
    return
  }
  Set-Value2 $cell $text
}

function Get-CellText($v, [string]$header) {
  # A cell value as export text. Dates as yyyy-MM-dd; whole numbers without a decimal point.
  if ($null -eq $v) { return '' }
  $inv = [Globalization.CultureInfo]::InvariantCulture
  if ($v -is [double]) {
    if ($header -eq 'Date') { return [DateTime]::FromOADate($v).ToString('yyyy-MM-dd') }
    if ($v -eq [Math]::Floor($v)) { return ([long]$v).ToString($inv) }
    return $v.ToString('R', $inv)
  }
  return [string]$v
}

function ConvertTo-CsvField([string]$s) {
  # RFC 4180: quote a field that holds a comma, a quote or a line break. Line breaks become LF.
  $cr = [string][char]13
  $lf = [string][char]10
  $s = $s.Replace($cr + $lf, $lf).Replace($cr, $lf)
  if ($s.Contains(',') -or $s.Contains('"') -or $s.Contains($lf) -or ($s -ne $s.Trim())) {
    return '"' + $s.Replace('"', '""') + '"'
  }
  return $s
}

function Get-NextId([System.Collections.Generic.List[string]]$ids, [string]$prefix, [int]$width) {
  $max = 0
  foreach ($i in $ids) {
    if ($i -match ('^' + $prefix + '-(\d+)$')) { $n = [int]$Matches[1]; if ($n -gt $max) { $max = $n } }
  }
  return ('{0}-{1}' -f $prefix, ($max + 1).ToString().PadLeft($width, '0'))
}

# ---- main -------------------------------------------------------------------

$writing = ($Action -eq 'add' -or $Action -eq 'set')
$locked = Test-Locked $Path
if ($writing -and $locked) {
  Write-Output 'ERROR: the workbook is open in Excel (or locked). Nothing was changed. Close it and run again.'
  exit 2
}
if ($Action -eq 'export' -and -not $ForceOverwrite) {
  $guardDir = $OutDir
  if (-not $guardDir) { $guardDir = Join-Path (Split-Path -Parent $Path) 'storyboard' }
  if (Test-Path -LiteralPath (Join-Path $guardDir 'stories.csv')) {
    Write-Output 'ERROR: the CSV files are the record (ADR-0015). Export would overwrite them from the workbook. Nothing was changed. Use -ForceOverwrite only if the workbook is the newer copy.'
    exit 4
  }
}

$code = 0
$xl = $null
$wb = $null
try {
  $xl = New-Object -ComObject Excel.Application
  if ($xl.Workbooks.Count -gt 0) {
    # We were handed a running instance with the owner's workbooks. Leave it alone.
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
    $xl = $null
    throw 'Could not start a separate Excel instance.'
  }
  $xl.Visible = $false
  $xl.DisplayAlerts = $false
  $wb = $xl.Workbooks.Open($Path, 0, (-not $writing))

  switch ($Action) {

    'read' {
      if (-not $Sheet) { throw 'read needs -Sheet.' }
      $ws = $wb.Worksheets.Item($Sheet)
      $h = Get-HeaderMap $ws
      $want = @($h.Keys)
      if ($Columns) {
        $want = @($Columns.Split(',') | ForEach-Object { $_.Trim() })
        foreach ($w in $want) { if (-not $h.Contains($w)) { throw "No column '$w' on $Sheet." } }
      }
      $wCol = $null; $wVal = $null
      if ($Where) {
        $parts = $Where.Split('=', 2)
        $wCol = $parts[0].Trim(); $wVal = $parts[1].Trim()
        if (-not $h.Contains($wCol)) { throw "No column '$wCol' on $Sheet." }
      }
      $last = Get-LastRow $ws
      $rows = New-Object System.Collections.ArrayList
      if ($last -ge 2) {
        $data = $ws.Range($ws.Cells.Item(2, 1), $ws.Cells.Item($last, $h.Count)).Value2
        for ($i = 1; $i -le ($last - 1); $i++) {
          if ($wCol -and ((Get-Text $data.GetValue($i, $h[$wCol])) -ne $wVal)) { continue }
          $o = [ordered]@{}
          foreach ($w in $want) {
            $v = $data.GetValue($i, $h[$w])
            if ($w -eq 'Date' -and $v -is [double]) { $v = [DateTime]::FromOADate($v).ToString('yyyy-MM-dd') }
            if ($null -eq $v) { $v = '' }
            $o[$w] = $v
          }
          [void]$rows.Add($o)
        }
      }
      $json = ConvertTo-Json -InputObject @($rows) -Depth 3
      $bs = [string][char]92
      $json = $json.Replace($bs + 'u0027', "'").Replace($bs + 'u003c', '<').Replace($bs + 'u003e', '>').Replace($bs + 'u0026', '&')
      if ($OutFile) {
        [System.IO.File]::WriteAllText($OutFile, $json, (New-Object System.Text.UTF8Encoding($false)))
        Write-Output "$($rows.Count) rows from $Sheet written to $OutFile"
      } else {
        Write-Output $json
      }
      if ($locked) { Write-Output 'NOTE: the workbook is open in Excel. This is the last saved version.' }
    }

    'add' {
      if (-not $JsonPath) { throw 'add needs -JsonPath.' }
      $obj = Get-Content -LiteralPath $JsonPath -Raw -Encoding UTF8 | ConvertFrom-Json
      $props = @{}
      foreach ($p in $obj.PSObject.Properties) { $props[$p.Name] = Get-Text $p.Value }
      if (-not $Sheet) { $Sheet = $props['_sheet'] }
      $props.Remove('_sheet')
      if ($Sheet -ne 'Intake' -and $Sheet -ne 'Stories') { throw 'add works on Intake and Stories only. A new epic changes the Board layout; do that with the owner.' }
      $ws = $wb.Worksheets.Item($Sheet)
      $h = Get-HeaderMap $ws
      $idHeader = @($h.Keys)[0]
      foreach ($k in @($props.Keys)) {
        if (-not $h.Contains($k)) { throw "No column '$k' on $Sheet." }
        Assert-Writable $Sheet $k
      }
      $ids = Get-Ids $wb $Sheet
      if (-not $props.ContainsKey($idHeader) -or $props[$idHeader] -eq '') {
        if ($Sheet -eq 'Intake') { $props[$idHeader] = Get-NextId $ids 'IN' 3 }
        elseif ($props['Epic ID'] -eq 'EP-00') { $props[$idHeader] = Get-NextId $ids 'DL' 2 }
        else { throw 'A product story needs its Story ID (ST-nnn, the backlog number).' }
      }
      $newId = $props[$idHeader]
      if ($Sheet -eq 'Intake' -and $newId -notmatch '^IN-\d{3}$') { throw "Bad intake ID '$newId'." }
      if ($Sheet -eq 'Stories' -and $newId -notmatch '^(ST-\d{3}|DL-\d{2})$') { throw "Bad story ID '$newId'." }
      if ($ids -ccontains $newId) { throw "$newId already exists on $Sheet." }
      if ($Sheet -eq 'Stories') {
        if (-not $props.ContainsKey('Status') -or $props['Status'] -eq '') { $props['Status'] = 'Draft' }
        if ($props['Status'] -ne 'Draft') { throw 'A new story starts as Draft.' }
        if ($props['Depends on'] -match [regex]::Escape($newId)) { throw 'A story cannot depend on itself.' }
      }
      if ($Sheet -eq 'Intake' -and (-not $props.ContainsKey('Date') -or $props['Date'] -eq '')) {
        $props['Date'] = (Get-Date).ToString('yyyy-MM-dd')
      }
      if ($Sheet -eq 'Intake' -and $props['Channel'] -eq 'Emulated') {
        if (-not $props.ContainsKey($Basis) -or -not $props[$Basis].StartsWith('Basis:')) {
          throw "An emulated record must name its basis: '$Basis' must start with 'Basis:' and cite the docs."
        }
      }
      foreach ($req in $Required[$Sheet]) {
        if (-not $props.ContainsKey($req) -or $props[$req].Trim() -eq '') { throw "'$req' is required." }
      }
      foreach ($k in @($props.Keys)) { if ($k -ne $idHeader) { Assert-Value $wb $Sheet $k $props[$k] } }
      $row = (Get-LastRow $ws) + 1
      $probe = $FormulaCols[$Sheet][0]
      if (-not $ws.Cells.Item($row, $h[$probe]).HasFormula) { throw "The prepared rows on $Sheet are used up (row $row has no formulas). Extend the sheet first." }
      foreach ($k in @($props.Keys)) { Set-CellValue $ws $row $h[$k] $k $props[$k] }
      $xl.CalculateFull()
      [void]$ws.Rows.Item($row).AutoFit()
      $wb.Save()
      Write-Output "added $newId on $Sheet row $row"
    }

    'set' {
      if (-not $Sheet -or -not $Id -or -not $Column) { throw 'set needs -Sheet, -Id and -Column.' }
      if (@('Intake', 'Stories', 'Epics') -notcontains $Sheet) { throw 'set works on Intake, Stories and Epics.' }
      $ws = $wb.Worksheets.Item($Sheet)
      $h = Get-HeaderMap $ws
      if (-not $h.Contains($Column)) { throw "No column '$Column' on $Sheet." }
      if ($h[$Column] -eq 1) { throw 'An ID is never changed.' }
      Assert-Writable $Sheet $Column
      $row = Find-Row $ws $Id
      if ($row -eq 0) { throw "$Id not found on $Sheet." }
      Assert-Value $wb $Sheet $Column $Value
      $old = Get-Text $ws.Cells.Item($row, $h[$Column]).Value2
      $extra = ''
      if ($Sheet -eq 'Stories') {
        if ($Column -eq 'Status') {
          if (-not $Allowed.ContainsKey($old)) { throw "Current status '$old' is not a known state." }
          if ($Allowed[$old].Count -eq 0) { throw "'$old' is a final state. A new need is a new intake record and a new story. See .claude/state.md." }
          if ($Allowed[$old] -notcontains $Value) { throw "Transition '$old' -> '$Value' is not allowed. From '$old' a story may go to: $($Allowed[$old] -join ', '). See .claude/state.md." }
          if ($old -eq 'Draft' -and $Value -eq 'In sprint') {
            $ready = Get-Text $ws.Cells.Item($row, $h['Ready check']).Value2
            if ($ready -ne 'Ready') { throw "$Id is not Ready. The owner must confirm it first." }
          }
        }
        if ($Contract -contains $Column) {
          $now = Get-Text $ws.Cells.Item($row, $h['Status']).Value2
          if (@('Draft', 'Parked') -notcontains $now) { throw "$Id is '$now'. Its contract is fixed once it leaves Draft. Log a new intake record and draft a new story." }
          $confirmed = Get-Text $ws.Cells.Item($row, $h['Confirmed by owner']).Value2
          if ($confirmed -eq 'Yes') {
            if (-not $Reconfirm) { throw "$Id is confirmed by the owner. Changing '$Column' changes its contract. Run again with -Reconfirm to clear the confirmation, then ask the owner to confirm again." }
            $ws.Cells.Item($row, $h['Confirmed by owner']).ClearContents() | Out-Null
            $extra = ' (confirmation cleared; the owner must confirm again)'
          }
        }
      }
      Set-CellValue $ws $row $h[$Column] $Column $Value
      $xl.CalculateFull()
      [void]$ws.Rows.Item($row).AutoFit()
      $wb.Save()
      Write-Output "$Sheet ${Id}: '$Column' changed from '$old' to '$Value'$extra"
    }

    'export' {
      if (-not $OutDir) { $OutDir = Join-Path (Split-Path -Parent $Path) 'storyboard' }
      if (-not (Test-Path -LiteralPath $OutDir)) { [void](New-Item -ItemType Directory -Path $OutDir) }
      $OutDir = (Resolve-Path -LiteralPath $OutDir).Path
      $xl.CalculateFull()
      $utf8 = New-Object System.Text.UTF8Encoding($false)
      $lf = [string][char]10
      # Board is left out: it holds only formulas over the other sheets.
      foreach ($name in 'Intake', 'Epics', 'Stories', 'Personas', 'Lists', 'Guide') {
        $ws = $wb.Worksheets.Item($name)
        if ($name -eq 'Guide') {
          # No header row and no ID column: every used row, two columns.
          $headers = @('Label', 'Text')
          $first = 1
          $last = $ws.UsedRange.Row + $ws.UsedRange.Rows.Count - 1
        } else {
          $headers = @((Get-HeaderMap $ws).Keys)
          $first = 2
          $last = Get-LastRow $ws
          if ($name -eq 'Lists') {
            # The lists have different lengths. Take the longest.
            for ($c = 1; $c -le $headers.Count; $c++) {
              $r = 1
              while ((Get-Text $ws.Cells.Item($r + 1, $c).Value2) -ne '') { $r++ }
              if ($r -gt $last) { $last = $r }
            }
          }
        }
        $lines = New-Object System.Collections.Generic.List[string]
        $lines.Add((($headers | ForEach-Object { ConvertTo-CsvField $_ }) -join ','))
        $count = 0
        if ($last -ge $first) {
          $data = $ws.Range($ws.Cells.Item($first, 1), $ws.Cells.Item($last, $headers.Count)).Value2
          for ($i = 1; $i -le ($last - $first + 1); $i++) {
            $fields = New-Object System.Collections.Generic.List[string]
            $any = $false
            for ($c = 1; $c -le $headers.Count; $c++) {
              $t = Get-CellText $data.GetValue($i, $c) $headers[$c - 1]
              if ($t -ne '') { $any = $true }
              $fields.Add((ConvertTo-CsvField $t))
            }
            if ($any) { $lines.Add(($fields -join ',')); $count++ }
          }
        }
        $file = Join-Path $OutDir ($name.ToLower() + '.csv')
        [System.IO.File]::WriteAllText($file, (($lines -join $lf) + $lf), $utf8)
        Write-Output ("exported {0}: {1} rows" -f ($name.ToLower() + '.csv'), $count)
      }
      Write-Output "export folder: $OutDir"
      if ($locked) { Write-Output 'NOTE: the workbook is open in Excel. This is the last saved version.' }
    }

    'check' {
      $xl.CalculateFull()
      $faults = New-Object System.Collections.Generic.List[string]
      $errors = 0
      foreach ($ws in $wb.Worksheets) {
        try { $errors += $ws.UsedRange.SpecialCells(-4123, 16).Count } catch { }
      }
      if ($errors -gt 0) { $faults.Add("$errors formula cells show an error") }

      $st = $wb.Worksheets.Item('Stories')
      $h = Get-HeaderMap $st
      $last = Get-LastRow $st
      $intakeIds = Get-Ids $wb 'Intake'
      $epicIds = Get-Ids $wb 'Epics'
      $storyIds = Get-Ids $wb 'Stories'
      $byStatus = [ordered]@{}
      $confirmed = 0; $ready = 0
      $seen = @{}
      if ($last -ge 2) {
        $data = $st.Range($st.Cells.Item(2, 1), $st.Cells.Item($last, $h.Count)).Value2
        for ($i = 1; $i -le ($last - 1); $i++) {
          $sid = Get-Text $data.GetValue($i, 1)
          $status = Get-Text $data.GetValue($i, $h['Status'])
          $isReady = (Get-Text $data.GetValue($i, $h['Ready check'])) -eq 'Ready'
          if ($seen.ContainsKey($sid)) { $faults.Add("duplicate story ID $sid") } else { $seen[$sid] = $true }
          if (-not $byStatus.Contains($status)) { $byStatus[$status] = 0 }
          $byStatus[$status]++
          if ((Get-Text $data.GetValue($i, $h['Confirmed by owner'])) -eq 'Yes') { $confirmed++ }
          if ($isReady) { $ready++ }
          if (-not $Allowed.ContainsKey($status)) { $faults.Add("$sid has unknown status '$status'") }
          if (@('In sprint', 'In progress', 'In review', 'Done') -contains $status -and -not $isReady) {
            $faults.Add("$sid is '$status' but its Ready check is not Ready")
          }
          if (-not ($epicIds -ccontains (Get-Text $data.GetValue($i, $h['Epic ID'])))) { $faults.Add("$sid names an unknown epic") }
          $cited = @([regex]::Matches((Get-Text $data.GetValue($i, $h['Source intake'])), 'IN-\d+') | ForEach-Object { $_.Value })
          if ($cited.Count -eq 0) { $faults.Add("$sid cites no intake record") }
          foreach ($c in $cited) {
            if (-not ($intakeIds -ccontains $c)) { $faults.Add("$sid cites missing intake record $c") }
          }
          foreach ($c in ([regex]::Matches((Get-Text $data.GetValue($i, $h['Depends on'])), '(?:ST|DL)-\d+') | ForEach-Object { $_.Value })) {
            if (-not ($storyIds -ccontains $c)) { $faults.Add("$sid depends on missing story $c") }
            if ($c -eq $sid) { $faults.Add("$sid depends on itself") }
          }
        }
      }
      $in = $wb.Worksheets.Item('Intake')
      $ih = Get-HeaderMap $in
      $byDisp = [ordered]@{}
      foreach ($d in (Get-ColumnValues $in $ih['Disposition'])) {
        if (-not $byDisp.Contains($d)) { $byDisp[$d] = 0 }
        $byDisp[$d]++
      }
      Write-Output ("stories: {0} | confirmed by owner: {1} | ready: {2}" -f $storyIds.Count, $confirmed, $ready)
      Write-Output ("by status: " + (($byStatus.Keys | ForEach-Object { "$_ $($byStatus[$_])" }) -join ', '))
      Write-Output ("intake records: {0} | {1}" -f $intakeIds.Count, (($byDisp.Keys | ForEach-Object { "$_ $($byDisp[$_])" }) -join ', '))
      Write-Output ("epics: {0}" -f $epicIds.Count)
      if ($locked) { Write-Output 'NOTE: the workbook is open in Excel. This is the last saved version.' }
      if ($faults.Count -eq 0) { Write-Output 'faults: none' }
      else { Write-Output ("faults: " + $faults.Count); $faults | ForEach-Object { Write-Output "  - $_" }; $code = 3 }
    }
  }
}
catch {
  Write-Output ("ERROR: " + $_.Exception.Message + " (line " + $_.InvocationInfo.ScriptLineNumber + ")")
  $code = 1
}
finally {
  if ($wb) { try { $wb.Close($false) } catch { } }
  if ($xl) {
    try { $xl.Quit() } catch { }
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($xl)
  }
}
exit $code
