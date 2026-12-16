
import os
import sys
import time
import ctypes
import subprocess
import platform
from datetime import datetime

APP_NAME = "VESPER PROTECTOR"
VERSION = "1.0.0"

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except Exception:
        return False

def run_ps(command, timeout=None):
    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-ExecutionPolicy", "Bypass",
                "-Command", command
            ],
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode, result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return 1, "", "Operation timed out."
    except Exception as e:
        return 1, "", str(e)

def clear():
    os.system("cls")

def banner():
    clear()
    print(r"""
 __      ______  _____  _____  ______ _____
 \ \    / / __ \|  __ \|  __ \|  ____|  __ \
  \ \  / / |  | | |__) | |__) | |__  | |__) |
   \ \/ /| |  | |  ___/|  ___/|  __| |  _  /
    \  / | |__| | |    | |    | |____| | \ \
     \/   \____/|_|    |_|    |______|_|  \_\

          V E S P E R   P R O T E C T O R
                   SECURITY SUITE
    """)
    print("=" * 62)
    print(f" VERSION: {VERSION}  |  SYSTEM: {platform.system()}")
    print(f" TIME: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 62)

def wait():
    input("\nPress ENTER to continue...")

def defender_status():
    print("\n[ SYSTEM SECURITY STATUS ]\n")

    command = (
        "Get-MpComputerStatus | "
        "Select-Object AntivirusEnabled,RealTimeProtectionEnabled,"
        "AntivirusSignatureLastUpdated,QuickScanAge,FullScanAge | "
        "Format-List"
    )

    code, output, error = run_ps(command, timeout=30)

    if code == 0 and output:
        print(output)
    else:
        print("Could not retrieve Defender status.")
        if error:
            print(error)

def update_defender():
    print("\n[ SECURITY INTELLIGENCE UPDATE ]")
    print("Connecting to Microsoft Defender...")

    code, output, error = run_ps(
        "Update-MpSignature",
        timeout=600
    )

    if code == 0:
        print("\n[ SUCCESS ] Security intelligence update completed.")
        if output:
            print(output)
    else:
        print("\n[ ERROR ] Update could not be completed.")
        print(error or output)

def quick_scan():
    print("\n[ QUICK THREAT SCAN ]")
    print("Starting Microsoft Defender Quick Scan...")
    print("Please wait. Do not shut down your PC.")

    code, output, error = run_ps(
        "Start-MpScan -ScanType QuickScan",
        timeout=None
    )

    if code == 0:
        print("\n[ COMPLETE ] Quick scan finished.")
        print("Check Protection History for detected threats.")
    else:
        print("\n[ ERROR ] Scan could not be started.")
        print(error or output)

def full_scan():
    print("\n[ FULL SYSTEM SCAN ]")
    print("Starting Microsoft Defender Full Scan...")
    print("This may take a long time.")

    code, output, error = run_ps(
        "Start-MpScan -ScanType FullScan",
        timeout=None
    )

    if code == 0:
        print("\n[ COMPLETE ] Full scan finished.")
        print("Review Microsoft Defender Protection History.")
    else:
        print("\n[ ERROR ] Scan could not be started.")
        print(error or output)

def threat_history():
    print("\n[ THREAT DETECTION HISTORY ]")

    command = (
        "Get-MpThreatDetection | "
        "Select-Object InitialDetectionTime,ThreatID,ActionSuccess,"
        "ThreatStatusID | Format-List"
    )

    code, output, error = run_ps(command, timeout=30)

    if code == 0 and output:
        print(output)
    elif code == 0:
        print("No threat detection records were returned.")
    else:
        print("Unable to retrieve threat history.")
        print(error or output)

def startup_check():
    print("\n[ STARTUP SECURITY AUDIT ]")

    command = r"""
    $paths = @(
      'HKCU:\Software\Microsoft\Windows\CurrentVersion\Run',
      'HKLM:\Software\Microsoft\Windows\CurrentVersion\Run',
      'HKLM:\Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run'
    )
    foreach ($path in $paths) {
      if (Test-Path $path) {
        Write-Output "`n$path"
        Get-ItemProperty $path |
          Format-List
      }
    }
    """

    code, output, error = run_ps(command, timeout=30)

    if code == 0 and output:
        print(output)
    else:
        print("No startup entries found or access unavailable.")
        if error:
            print(error)

def temp_cleanup():
    print("\n[ TEMPORARY FILE CLEANUP ]")
    print("This only targets files in your Windows user TEMP folder.")

    temp_dir = os.environ.get("TEMP")

    if not temp_dir or not os.path.isdir(temp_dir):
        print("Temporary folder unavailable.")
        return

    try:
        files = os.listdir(temp_dir)
        print(f"Items found: {len(files)}")
    except OSError as e:
        print(f"Cannot access TEMP folder: {e}")
        return

    confirm = input(
        "\nDelete accessible temporary files? (yes/no): "
    ).strip().lower()

    if confirm != "yes":
        print("Cleanup cancelled.")
        return

    removed = 0
    skipped = 0

    for name in files:
        path = os.path.join(temp_dir, name)

        try:
            if os.path.isfile(path) and not os.path.islink(path):
                os.remove(path)
                removed += 1
            elif os.path.isdir(path) and not os.path.islink(path):
                import shutil
                shutil.rmtree(path)
                removed += 1
            else:
                skipped += 1
        except (OSError, PermissionError):
            skipped += 1

    print(f"\nCleanup complete.")
    print(f"Removed: {removed}")
    print(f"Skipped / in use: {skipped}")

def main():
    if platform.system() != "Windows":
        print("VESPER PROTECTOR requires Windows.")
        return

    while True:
        banner()

        print("\n [ SECURITY OPERATIONS ]\n")
        print("  [1] System Security Status")
        print("  [2] Update Defender Signatures")
        print("  [3] Quick Threat Scan")
        print("  [4] Full System Scan")
        print("  [5] Threat Detection History")
        print("  [6] Startup Security Audit")
        print("  [7] Temporary File Cleanup")
        print("  [0] Exit")

        choice = input("\n VESPER >> ").strip()

        if choice == "1":
            defender_status()
        elif choice == "2":
            update_defender()
        elif choice == "3":
            quick_scan()
        elif choice == "4":
            full_scan()
        elif choice == "5":
            threat_history()
        elif choice == "6":
            startup_check()
        elif choice == "7":
            temp_cleanup()
        elif choice == "0":
            print("\nVESPER PROTECTOR shutting down.")
            break
        else:
            print("Invalid selection.")

        wait()

if __name__ == "__main__":
    main()
