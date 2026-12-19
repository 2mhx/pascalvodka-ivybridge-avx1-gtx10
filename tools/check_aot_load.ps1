param(
    [string]$ImageDir = 'C:\PV098\cache\images'
)
$ErrorActionPreference = 'Stop'
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class NL {
  [DllImport("kernel32.dll", SetLastError=true, CharSet=CharSet.Unicode)]
  public static extern IntPtr LoadLibraryExW(string lpFileName, IntPtr hFile, uint dwFlags);
  [DllImport("kernel32.dll", SetLastError=true)]
  public static extern bool FreeLibrary(IntPtr hModule);
}
"@
$files = Get-ChildItem -Path $ImageDir -Filter 'victory-ivb-*.dll' | Sort-Object Name
if (-not $files -or $files.Count -eq 0) {
    Write-Output "No victory-ivb-*.dll images found in $ImageDir"
    exit 2
}
$failed = 0
foreach ($file in $files) {
    $p = $file.FullName
    $h = [NL]::LoadLibraryExW($p, [IntPtr]::Zero, 0)
    $err = [Runtime.InteropServices.Marshal]::GetLastWin32Error()
    $ok = ($h -ne [IntPtr]::Zero)
    Write-Output ('LOADCHECK ' + $file.Name + ' ok=' + $ok + ' err=' + $err)
    if ($ok) {
        [void][NL]::FreeLibrary($h)
    } else {
        $failed++
    }
}
Write-Output ('LOADCHECK TOTAL files=' + $files.Count + ' failed=' + $failed)
if ($failed -gt 0) { exit 1 } else { exit 0 }
