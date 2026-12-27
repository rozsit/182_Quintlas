; Inno Setup script for the Windows installer.
; Built by: python packaging/build.py  (passes /DAppVersion=x.y.z)

#ifndef AppVersion
  #define AppVersion "1.0.0"
#endif
#define AppName "Quintlas"
#define AppExe "Quintlas.exe"
#define AppPublisher "Tamas Rozsahegyi aka rozsit"
#define AppUrl "https://github.com/rozsit/182_Quintlas"

[Setup]
; never change the AppId: Windows uses it to recognise updates of the same app
AppId={{BCDDFC18-25E4-4D1F-AF0E-E99B0F3DE89C}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppUrl}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
; installs for the current user without admin rights; the user may choose all users
PrivilegesRequired=lowest
PrivilegesRequiredOverridesAllowed=dialog
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=..\LICENSE
SetupIconFile=..\resources\icons\quintlas.ico
UninstallDisplayIcon={app}\{#AppExe}
OutputDir=..\dist\installer
OutputBaseFilename=Quintlas-{#AppVersion}-setup
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "hungarian"; MessagesFile: "compiler:Languages\Hungarian.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[InstallDelete]
; files of an earlier version must not stay behind after an update
Type: filesandordirs; Name: "{app}\_internal"

[Files]
Source: "..\dist\Quintlas\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppExe}"; AppUserModelID: "rozsit.Quintlas"
Name: "{group}\{cm:UninstallProgram,{#AppName}}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppExe}"; AppUserModelID: "rozsit.Quintlas"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,{#AppName}}"; Flags: nowait postinstall skipifsilent

[CustomMessages]
english.RemoveUserData=Also delete your saved games, high scores and settings?
hungarian.RemoveUserData=A mentett játékokat, a rekordokat és a beállításokat is törölje?

[Code]
// The game keeps the data of the player in %LOCALAPPDATA%\Quintlas.
// Ask on uninstall; silent uninstalls keep the data (default answer: No).
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    DataDir := ExpandConstant('{localappdata}\Quintlas');
    if DirExists(DataDir) then
      if SuppressibleMsgBox(CustomMessage('RemoveUserData'), mbConfirmation, MB_YESNO or MB_DEFBUTTON2, IDNO) = IDYES then
        DelTree(DataDir, True, True, True);
  end;
end;
