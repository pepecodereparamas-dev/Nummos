; Script de Inno Setup para Nummos
; Empaqueta la carpeta generada por PyInstaller (dist\Nummos\) en un instalador .exe
;
; 1. Descarga Inno Setup (gratis): https://jrsoftware.org/isdl.php
; 2. Abre este archivo con el "Inno Setup Compiler"
; 3. Pulsa "Compile" (o F9)
; 4. El instalador queda en la carpeta Output\

#define MyAppName "Nummos"
#define MyAppVersion "1.0.0"
; TODO: pon tu nombre/empresa
#define MyAppPublisher "Reparamas.es"
#define MyAppExeName "Nummos.exe"
; TODO: ajusta si tu carpeta dist queda en otra ruta
#define MyAppSourceDir "dist\Nummos"

[Setup]
; genera un GUID propio en: Tools > Generate GUID, y reemplaza el valor de abajo
AppId={{BFC38659-7C6B-4856-8A5B-E6485D571076}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
OutputDir=Output
OutputBaseFilename=NummosSetup
Compression=lzma2
SolidCompression=yes
SetupIconFile=front\assets\icons\nummos_icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
; PrivilegesRequired=lowest instala solo para el usuario actual, sin pedir admin
; (cambia a "admin" si necesitas escribir en Program Files)
PrivilegesRequired=lowest

[Languages]
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"

[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el Escritorio"; GroupDescription: "Accesos directos adicionales:"

[Files]
; Copia TODO el contenido de la carpeta onedir, recursivamente
Source: "{#MyAppSourceDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{group}\Desinstalar {#MyAppName}"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "Ejecutar {#MyAppName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Asegura que se borre todo al desinstalar (por si la app genera archivos propios en su carpeta)
Type: filesandordirs; Name: "{app}"
