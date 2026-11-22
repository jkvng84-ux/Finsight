
#define MyAppName "FinSight"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "FinSight"

[Setup]
AppId={{A72B8E10-61CF-4F62-9B24-7A4B1B9A3E21}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\FinSight
DefaultGroupName=FinSight
OutputDir=..\installer_output
OutputBaseFilename=FinSight_Setup
Compression=lzma
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
UninstallDisplayIcon={app}\FinSight.exe

[Files]
Source: "..\dist\FinSight\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\FinSight"; Filename: "{app}\FinSight.exe"
Name: "{autodesktop}\FinSight"; Filename: "{app}\FinSight.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional icons:"

[Run]
Filename: "{app}\FinSight.exe"; Description: "Launch FinSight"; Flags: postinstall nowait skipifsilent
