; Installeur Windows (Inno Setup 6), appelé par construire_windows.py. Installation pour l'utilisateur seul, sans droits
; administrateur ; la désinstallation se fait par « Applications installées » de Windows.
[Setup]
AppId={{7E1C9C1A-5B7B-4D53-9C55-EDITEURPDF01}
AppName=Éditeur de PDF avancé
AppVersion={#Version}
DefaultDirName={localappdata}\Programs\Editeur-PDF-avance
DefaultGroupName=Éditeur de PDF avancé
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=LICENSE
OutputDir=dist
OutputBaseFilename=Editeur-PDF-avance-{#Version}-windows
Compression=lzma2
SolidCompression=yes

[Languages]
Name: "fr"; MessagesFile: "compiler:Languages\French.isl"

[Tasks]
Name: "bureau"; Description: "Raccourci sur le Bureau"

[Files]
Source: "dist\app\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion

[Icons]
Name: "{group}\Éditeur de PDF avancé"; Filename: "{app}\python\pythonw.exe"; Parameters: "-X utf8 ""{app}\scripts\pdf_page_picker.py"""; WorkingDir: "{userdocs}"
Name: "{autodesktop}\Éditeur de PDF avancé"; Filename: "{app}\python\pythonw.exe"; Parameters: "-X utf8 ""{app}\scripts\pdf_page_picker.py"""; WorkingDir: "{userdocs}"; Tasks: bureau

[Run]
Filename: "{app}\python\pythonw.exe"; Parameters: "-X utf8 ""{app}\scripts\pdf_page_picker.py"""; Description: "Lancer l'éditeur"; Flags: postinstall nowait skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
