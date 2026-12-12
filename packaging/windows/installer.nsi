; NSIS installer script for Legacy of Wizards.
; Expects dist\LegacyOfWizards\ (a PyInstaller --onedir build) to exist next
; to this script's working directory (see .github/workflows/release.yml).
; --onedir is used instead of --onefile because the onefile bootloader is
; frequently flagged and deleted by Windows Defender's heuristics on
; GitHub-hosted runners.

!define APPNAME "Legacy of Wizards"
!define COMPANY "HurricaneDevelopment"
!ifndef VERSION
  !define VERSION "0.0.0"
!endif

Name "${APPNAME}"
; Relative paths (here and in the File directive below) resolve against
; this script's own directory, so ..\.. gets back to the repo root.
OutFile "..\..\LegacyOfWizardsSetup-${VERSION}.exe"
InstallDir "$PROGRAMFILES64\${APPNAME}"
RequestExecutionLevel admin

Page directory
Page instfiles
UninstPage uninstConfirm
UninstPage instfiles

Section "Install"
  SetOutPath "$INSTDIR"
  ; NSIS resolves relative File paths against this .nsi script's own
  ; directory (packaging\windows\), not the compiler's working directory,
  ; hence the ..\.. back up to the repo root's dist\ output.
  File /r "..\..\dist\LegacyOfWizards\*.*"

  CreateDirectory "$SMPROGRAMS\${APPNAME}"
  CreateShortCut "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk" "$INSTDIR\LegacyOfWizards.exe"
  CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\LegacyOfWizards.exe"

  WriteUninstaller "$INSTDIR\Uninstall.exe"

  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" \
    "DisplayName" "${APPNAME}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" \
    "UninstallString" "$INSTDIR\Uninstall.exe"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" \
    "Publisher" "${COMPANY}"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}" \
    "DisplayVersion" "${VERSION}"
SectionEnd

Section "Uninstall"
  RMDir /r "$INSTDIR"

  Delete "$SMPROGRAMS\${APPNAME}\${APPNAME}.lnk"
  RMDir "$SMPROGRAMS\${APPNAME}"
  Delete "$DESKTOP\${APPNAME}.lnk"

  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\${APPNAME}"
SectionEnd
