$k='C:\Program Files\KiCad\10.0\bin\kicad-cli.exe'
Set-Location D:\repos\WSPRAmp-rev12
& $k pcb drc --schematic-parity --severity-all --format json --units mm -o sim\drc_rev12.json WSPRAmp-layout.kicad_pcb 2>&1 | Select -Last 2
$j = Get-Content sim\drc_rev12.json -Raw | ConvertFrom-Json
$j.violations | Group-Object type | Select Name,Count | ft -auto | Out-String
"unconnected: " + $j.unconnected_items.Count + "  parity: " + $j.schematic_parity.Count
$d = { param($v) $v.type + ' | ' + $v.description.Substring(0,[Math]::Min(90,$v.description.Length)) + ' | ' + (($v.items | % { ($_.description -replace "`n",' ').Substring(0,[Math]::Min(70,($_.description -replace "`n",' ').Length)) + ' @' + [math]::Round($_.pos.x,1) + ',' + [math]::Round($_.pos.y,1) }) -join ' ; ') }
$j.violations | ? { $_.type -notin 'lib_footprint_mismatch','silk_overlap' } | % { & $d $_ } | Select -First 40
$j.violations | ? { $_.type -eq 'silk_overlap' } | % { & $d $_ } | Select -First 12
$j.unconnected_items | % { 'UNCONN ' + (($_.items | % { $_.description + ' @' + [math]::Round($_.pos.x,1) + ',' + [math]::Round($_.pos.y,1) }) -join ' ; ') } | Select -First 20
$j.schematic_parity | % { 'PARITY ' + $_.type + ' | ' + $_.description + ' | ' + (($_.items | % { $_.description }) -join ';') } | Select -First 20
& $k pcb render --side top --quality basic --width 1800 --height 1300 -o sim\pcb_after_top.png WSPRAmp-layout.kicad_pcb 2>&1 | Select -Last 1
& $k pcb render --side bottom --quality basic --width 1800 --height 1300 -o sim\pcb_after_bottom.png WSPRAmp-layout.kicad_pcb 2>&1 | Select -Last 1
Copy-Item sim\pcb_after_top.png C:\Users\rober\grok_transfer\pcb_after_top.png -Force
Copy-Item sim\pcb_after_bottom.png C:\Users\rober\grok_transfer\pcb_after_bottom.png -Force
git checkout -- WSPRAmp-layout.kicad_pro

