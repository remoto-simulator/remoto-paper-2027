# Total processor use of the host (Windows) every 10 s, while the measurements run in the Linux
# virtual machine, whose load average does not see what else the host is running.
# Use: powershell -File host-cpu.ps1 <output csv>   (stop it when the measurements end)
param([string]$Out = 'cpu-windows.csv')
if (-not (Test-Path $Out)) { 'hora,cpu_total_pct' | Out-File -Encoding ascii $Out }
while ($true) {
    $v = (Get-CimInstance Win32_PerfFormattedData_PerfOS_Processor -Filter "Name='_Total'").PercentProcessorTime
    ('{0:HH:mm:ss},{1}' -f (Get-Date), $v) | Out-File -Encoding ascii -Append $Out
    Start-Sleep -Seconds 10
}
