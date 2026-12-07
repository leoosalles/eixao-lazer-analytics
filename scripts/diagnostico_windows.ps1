Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, OSArchitecture
Get-CimInstance Win32_ComputerSystem | Select-Object @{Name='RAM_GB';Expression={[math]::Round($_.TotalPhysicalMemory/1GB,2)}}
Get-CimInstance Win32_Processor | Select-Object Name, NumberOfLogicalProcessors, VirtualizationFirmwareEnabled
Get-PSDrive -PSProvider FileSystem | Select-Object Name,@{Name='Livre_GB';Expression={[math]::Round($_.Free/1GB,2)}}
if (Get-Command wsl -ErrorAction SilentlyContinue) { wsl --status; wsl --list --verbose }
foreach ($cmd in @('python','py','git','java','hadoop','hive','beeline','docker')) {
 if (Get-Command $cmd -ErrorAction SilentlyContinue) {
  Write-Output "${cmd}: localizado"
  switch ($cmd) { 'java' { & $cmd -version }; 'hadoop' { & $cmd version }; default { & $cmd --version } }
 } else { Write-Output "${cmd}: nao localizado" }
}
if (Get-Command docker -ErrorAction SilentlyContinue) { docker compose version; docker version; docker ps -a --format 'table {{.Image}}\t{{.Status}}' }
