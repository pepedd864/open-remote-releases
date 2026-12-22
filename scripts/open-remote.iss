[Setup]
AppId=org.openremote.app
AppName=OpenRemote
AppVersion={#AppVersion}
AppPublisher=OpenRemote
AppPublisherURL=https://github.com/pepedd864/open-remote-releases
DefaultDirName={autopf}\OpenRemote
DefaultGroupName=OpenRemote
DisableProgramGroupPage=yes
SetupIconFile={#AppIcon}
UninstallDisplayIcon={app}\OpenRemote.exe
OutputBaseFilename=open-remote-windows-x64-setup
VersionInfoVersion={#FileVersion}
VersionInfoProductName=OpenRemote
WizardStyle=modern
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
CloseApplications=yes
RestartApplications=no

[Files]
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\OpenRemote"; Filename: "{app}\OpenRemote.exe"; WorkingDir: "{app}"

[Run]
Filename: "{app}\OpenRemote.exe"; WorkingDir: "{app}"; Description: "{cm:LaunchProgram,OpenRemote}"; Flags: nowait postinstall skipifsilent
