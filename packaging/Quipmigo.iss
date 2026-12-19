; Windows 10/11 x64, per-user installer. Keep AppId and install mode stable.
#ifndef MyAppVersion
  #error MyAppVersion must be supplied by scripts/installer.cmd
#endif
[Setup]
AppId={{5D01C4EF-53E8-4DEB-B07C-37EE8CC6E500}
AppName=Quipmigo
AppVersion={#MyAppVersion}
AppVerName=Quipmigo {#MyAppVersion}
AppPublisher=Quipmigo
AppPublisherURL=https://github.com/horsemann07/quipmigo
AppUpdatesURL=https://github.com/horsemann07/quipmigo/releases
AppSupportURL=https://github.com/horsemann07/quipmigo/issues
DefaultDirName={localappdata}\Programs\Quipmigo
DefaultGroupName=Quipmigo
DisableProgramGroupPage=yes
DisableDirPage=yes
UsePreviousAppDir=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
SourceDir=..
OutputDir=output\installer
OutputBaseFilename=Quipmigo-v{#MyAppVersion}-Windows-x64-Setup
SetupIconFile=assets\branding\quipmigo.ico
UninstallDisplayIcon={app}\Quipmigo.exe
UninstallDisplayName=Quipmigo
VersionInfoVersion={#MyAppVersion}
VersionInfoProductName=Quipmigo
VersionInfoDescription=Quipmigo Windows Installer
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
AppMutex=Quipmigo.Desktop.Running.5D01C4EF
SetupMutex=Quipmigo.Setup.5D01C4EF
CloseApplications=no
RestartApplications=no
; No [InstallDelete] / [UninstallDelete] of the user's local data folder.
; Keep existing installation and uninstall log; install payload in place.

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional shortcuts:"; Flags: unchecked

[Files]
Source: "output\portable\Quipmigo\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Quipmigo"; Filename: "{app}\Quipmigo.exe"; Parameters: "--show"; WorkingDir: "{app}"
Name: "{userdesktop}\Quipmigo"; Filename: "{app}\Quipmigo.exe"; Parameters: "--show"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Quipmigo.exe"; Parameters: "--show"; Description: "Launch Quipmigo"; Flags: nowait postinstall skipifsilent

[Code]
// Remove only our own installed executable's startup entry on uninstall.
// Never write, delete, or otherwise touch the user's application data.
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Existing, Executable: String;
begin
  if CurUninstallStep = usUninstall then
  begin
    Executable := ExpandConstant('{app}\Quipmigo.exe');
    if RegQueryStringValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'Quipmigo', Existing) then
      if (CompareText(Existing, Executable) = 0) or
         (CompareText(Existing, '"' + Executable + '"') = 0) then
        RegDeleteValue(HKCU, 'Software\Microsoft\Windows\CurrentVersion\Run', 'Quipmigo');
  end;
end;
