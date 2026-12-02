$k='C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
& $k sch erc --severity-all --format json --units mm -o sim\erc_rev12.json WSPRAmp-layout.kicad_sch 2>&1 | Select -Last 3
if (Test-Path sim\erc_rev12.json) {
$j = Get-Content sim\erc_rev12.json -Raw | ConvertFrom-Json
$all = $j.sheets | % { $_.violations }
$all | Group-Object type | Select Name,Count | ft -auto | Out-String
$all | ? { $_.type -notin 'lib_symbol_issues' } | % { $_.type + ' | ' + (($_.items | % { $_.description + ' @' + $_.pos.x + ',' + $_.pos.y }) -join '; ') }
}
