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
PrivilegesRequired=admin
PrivilegesRequiredOverridesAllowed=commandline
UsePreviousPrivileges=no
UsePreviousTasks=yes
DisableDirPage=yes
ShowLanguageDialog=no
CloseApplications=yes
RestartApplications=no

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "chinesesimp"; MessagesFile: "compiler:Default.isl"

[LangOptions]
chinesesimp.LanguageName=简体中文
chinesesimp.LanguageID=$0804

[Messages]
chinesesimp.WizardSelectTasks=选择附加任务
chinesesimp.SelectTasksDesc=选择安装时要执行的附加任务。
chinesesimp.SelectTasksLabel2=请选择附加任务，然后点击「下一步」。
chinesesimp.LaunchProgram=启动 %1

[CustomMessages]
english.Helper=Install the system helper (recommended)
english.HelperHint=See and control the lock screen, sign-in screen and administrator prompts during remote sessions.
english.SetupPath=Choose the standard Program Files installation directory with administrator-only write access.
english.StopError=Cannot stop the system helper. End remote sessions and try again.
english.HelperFailed=OpenRemote was installed. You can install the system helper later in Settings.
english.RemoveFailed=The system helper could not be removed. Run the installer again to repair it.
english.MigrateFailed=Automatic migration was skipped or failed. Remove the old per-user installation from the original Windows account. If the app does not start, open it from Start.
chinesesimp.Helper=安装系统助手（推荐）
chinesesimp.HelperHint=远控时可以看到并操作锁屏、登录界面和管理员权限弹窗
chinesesimp.SetupPath=请使用默认的 Program Files 安装目录，并确保只有管理员可以写入。
chinesesimp.StopError=无法停止系统助手。请结束远控会话后重试。
chinesesimp.HelperFailed=开源远控已安装。系统助手安装失败，可稍后在设置中安装。
chinesesimp.RemoveFailed=系统助手未能移除，请重新运行安装程序修复。
chinesesimp.MigrateFailed=已跳过旧版迁移或迁移失败。请使用原 Windows 账号卸载按用户安装的旧版。如应用未启动，请从开始菜单打开。

[Tasks]
Name: "systemhelper"; Description: "{cm:Helper}"; GroupDescription: "{cm:HelperHint}"; Check: IsAdminInstallMode

[Files]
; Run the bundled CLI before any installed executable is trusted or replaced.
Source: "{#BundleDir}\open-remote.exe"; DestName: "setup-helper.exe"; Flags: dontcopy
; Reserved elevation entry point. The in-app ZIP never replaces its own worker.
Source: "{#BundleDir}\open-remote.exe"; DestDir: "{app}"; DestName: "OpenRemoteUpdate.exe"; Flags: ignoreversion; Check: IsAdminInstallMode
Source: "{#BundleDir}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{autoprograms}\OpenRemote"; Filename: "{app}\OpenRemote.exe"; WorkingDir: "{app}"

[Run]
Filename: "{app}\open-remote.exe"; Parameters: "service launch"; WorkingDir: "{app}"; Description: "{cm:LaunchProgram,OpenRemote}"; Flags: runhidden nowait postinstall skipifsilent runasoriginaluser

[Code]
var
  WorkerExtracted, StoppedForSetup: Boolean;

function RunHelper(const FileName, Args: String): Boolean;
var
  Code: Integer;
begin
  Result := Exec(FileName, 'service ' + Args, ExtractFileDir(FileName),
                 SW_HIDE, ewWaitUntilTerminated, Code) and (Code = 0);
  if not Result then Log(Format('Helper %s failed (%d)', [Args, Code]));
end;

procedure Warn(const Key: String);
begin
  Log(CustomMessage(Key));
  if not WizardSilent then
    SuppressibleMsgBox(CustomMessage(Key), mbInformation, MB_OK, IDOK);
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Worker: String;
begin
  Result := '';
  if not IsAdminInstallMode then Exit;
  if not WorkerExtracted then begin
    ExtractTemporaryFile('setup-helper.exe');
    WorkerExtracted := True;
  end;
  Worker := ExpandConstant('{tmp}\setup-helper.exe');
  if not RunHelper(Worker, 'check-setup "' + ExpandConstant('{app}') + '"') then begin
    Result := CustomMessage('SetupPath');
    Exit;
  end;
  if not RunHelper(Worker, 'stop-setup') then begin
    Result := CustomMessage('StopError');
    Exit;
  end;
  StoppedForSetup := True;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  Worker: String;
  Code: Integer;
begin
  if (CurStep <> ssPostInstall) or not IsAdminInstallMode then Exit;
  Worker := ExpandConstant('{app}\open-remote.exe');
  if WizardIsTaskSelected('systemhelper') then begin
    if not RunHelper(Worker, 'install') then begin
      { Never leave a stopped legacy registration pointing into HKCU. }
      RunHelper(Worker, 'uninstall');
      Warn('HelperFailed');
    end;
  end else if not RunHelper(Worker, 'uninstall') then
    Warn('RemoveFailed');
  StoppedForSetup := False;

  { Read HKCU and run its uninstaller only under the original, normal token.
    The CLI refuses elevated execution even if Setup was started as admin. }
  if not ExecAsOriginalUser(Worker, 'service migrate-user', ExpandConstant('{app}'),
                           SW_HIDE, ewWaitUntilTerminated, Code) or (Code <> 0) then
    Warn('MigrateFailed');
end;

procedure DeinitializeSetup;
begin
  if StoppedForSetup then
    RunHelper(ExpandConstant('{tmp}\setup-helper.exe'), 'resume-safe');
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Worker: String;
  Code: Integer;
  Removed: Boolean;
begin
  if CurUninstallStep <> usUninstall then Exit;
  Worker := ExpandConstant('{app}\open-remote.exe');
  Removed := RunHelper(Worker, 'uninstall-owned');
  { A per-user installation may have opted in manually after setup. }
  if not Removed and not IsAdminInstallMode then
    Removed := ShellExec('runas', Worker, 'service uninstall-owned', ExpandConstant('{app}'),
                         SW_HIDE, ewWaitUntilTerminated, Code) and (Code = 0);
  if not Removed then begin
    Log(CustomMessage('RemoveFailed'));
    if not UninstallSilent then
      SuppressibleMsgBox(CustomMessage('RemoveFailed'), mbError, MB_OK, IDOK);
  end;
end;
