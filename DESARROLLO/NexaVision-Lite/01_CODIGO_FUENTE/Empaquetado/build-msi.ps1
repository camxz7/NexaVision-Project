$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
foreach ($tool in 'heat.exe','candle.exe','light.exe') { Get-Command $tool -ErrorAction Stop | Out-Null }
$tmp = Join-Path ([System.IO.Path]::GetTempPath()) ("NexaVision-" + [guid]::NewGuid())
$payload = Join-Path $tmp 'payload'
try {
    New-Item -ItemType Directory -Path "$payload\01_CODIGO_FUENTE","$payload\INSTALADORES\Windows" -Force | Out-Null
    Copy-Item (Join-Path $root '01_CODIGO_FUENTE\Desktop') "$payload\01_CODIGO_FUENTE\Desktop" -Recurse
    Copy-Item (Join-Path $root '01_CODIGO_FUENTE\Empaquetado\LegacyLaunchers\NexaVision-386.exe') "$payload\INSTALADORES\Windows\NexaVision-386.exe"
    @'
<Wix xmlns="http://schemas.microsoft.com/wix/2006/wi">
  <Product Id="*" Name="NexaVision Lite" Language="1033" Version="0.7.0" Manufacturer="NexaVision" UpgradeCode="75D8DD9F-814E-5100-BC23-1BC94AAF9504">
    <Package InstallerVersion="500" Compressed="yes" InstallScope="perUser"/>
    <MajorUpgrade DowngradeErrorMessage="A newer version is installed."/>
    <MediaTemplate EmbedCab="yes"/>
    <Directory Id="TARGETDIR" Name="SourceDir">
      <Directory Id="LocalAppDataFolder"><Directory Id="INSTALLDIR" Name="NexaVision Lite"/></Directory>
      <Directory Id="ProgramMenuFolder"><Directory Id="AppMenuDir" Name="NexaVision Lite"/></Directory>
    </Directory>
    <DirectoryRef Id="AppMenuDir">
      <Component Id="ShortcutComponent" Guid="*">
        <Shortcut Id="AppShortcut" Name="NexaVision Lite" Target="[INSTALLDIR]INSTALADORES\Windows\NexaVision-386.exe" WorkingDirectory="INSTALLDIR"/>
        <RemoveFolder Id="RemoveAppMenu" On="uninstall"/>
        <RegistryValue Root="HKCU" Key="Software\NexaVision Lite" Name="Installed" Type="integer" Value="1" KeyPath="yes"/>
      </Component>
    </DirectoryRef>
    <Feature Id="Main" Title="NexaVision Lite" Level="1"><ComponentGroupRef Id="Payload"/><ComponentRef Id="ShortcutComponent"/></Feature>
  </Product>
</Wix>
'@ | Set-Content -Encoding UTF8 "$tmp\Product.wxs"
    & heat.exe dir $payload -cg Payload -gg -sreg -srd -dr INSTALLDIR -var var.Payload -out "$tmp\Payload.wxs"
    if ($LASTEXITCODE) { throw 'Heat failed' }
    & candle.exe "-dPayload=$payload" -out "$tmp\" "$tmp\Product.wxs" "$tmp\Payload.wxs"
    if ($LASTEXITCODE) { throw 'Candle failed' }
    & light.exe -out (Join-Path $root 'INSTALADORES\Windows\NexaVision-Lite-0.7.0.msi') "$tmp\Product.wixobj" "$tmp\Payload.wixobj"
    if ($LASTEXITCODE) { throw 'Light failed' }
} finally { Remove-Item -LiteralPath $tmp -Recurse -Force -ErrorAction SilentlyContinue }
