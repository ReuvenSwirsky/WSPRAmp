$ErrorActionPreference='Continue'
Set-Location D:\repos\WSPRAmp-rev12
$t="$env:TEMP\r12"; Remove-Item $t -Recurse -Force -EA SilentlyContinue; Expand-Archive C:\Users\rober\grok_transfer\r12.zip $t
Copy-Item "$t\out\WSPRAmp-layout.kicad_sch" WSPRAmp-layout.kicad_sch -Force
Copy-Item "$t\rev12_pcb.py" tools\rev12_pcb.py -Force
Copy-Item "$t\out\parts.json" tools\rev12_parts.json -Force
& 'C:\Program Files\KiCad\10.0\bin\python.exe' tools\rev12_pcb.py "$env:TEMP\pcb_base.kicad_pcb" WSPRAmp-layout.kicad_pcb tools\rev12_parts.json > sim\apply.log 2>&1; Get-Content sim\apply.log | ? { $_ -notmatch 'jenkins|assert' } | Select -Last 40



