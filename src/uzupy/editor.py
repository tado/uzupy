"""Builds and installs the bundled VS Code extension."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import zipfile
from importlib.resources import files
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

SOURCE = files("uzupy") / "vscode"

_TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json" />
  <Default Extension=".js" ContentType="application/javascript" />
  <Default Extension=".png" ContentType="image/png" />
  <Default Extension=".md" ContentType="text/markdown" />
  <Default Extension=".txt" ContentType="text/plain" />
  <Default Extension=".vsixmanifest" ContentType="text/xml" />
</Types>
"""
_MANIFEST = """<?xml version="1.0" encoding="utf-8"?>
<PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011">
  <Metadata>
    <Identity Language="en-US" Id={name} Version={version} Publisher={publisher} />
    <DisplayName>{title}</DisplayName>
    <Description xml:space="preserve">{description}</Description>
    <Properties>
      <Property Id="Microsoft.VisualStudio.Code.Engine" Value={engine} />
    </Properties>
    <Icon>extension/icon.png</Icon>
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code" /></Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
    <Asset Type="Microsoft.VisualStudio.Services.Icons.Default" Path="extension/icon.png" Addressable="true" />
  </Assets>
</PackageManifest>
"""


def build_vsix(directory: Path) -> Path:
    """Packs the extension into directory/uzupy-<version>.vsix."""
    p = json.loads((SOURCE / "package.json").read_text(encoding="utf-8"))
    manifest = _MANIFEST.format(
        name=quoteattr(p["name"]),
        version=quoteattr(p["version"]),
        publisher=quoteattr(p["publisher"]),
        title=escape(p["displayName"]),
        description=escape(p["description"]),
        engine=quoteattr(p["engines"]["vscode"]),
    )
    target = directory / f"{p['name']}-{p['version']}.vsix"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", _TYPES)
        z.writestr("extension.vsixmanifest", manifest)
        for name in ("package.json", *p["files"]):
            z.writestr(f"extension/{name}", (SOURCE / name).read_bytes())
    return target


def find_code() -> str | None:
    """VS Code's code command. If it is not on the PATH, also looks in the usual places on a Mac."""
    if found := shutil.which("code"):
        return found
    inside = "Visual Studio Code.app/Contents/Resources/app/bin/code"
    for base in (Path("/Applications"), Path.home() / "Applications"):
        if (base / inside).exists():
            return str(base / inside)
    return None


def install_vscode() -> None:
    command = find_code()
    if command is None:
        target = build_vsix(Path.cwd())
        sys.exit(
            f"Could not find VS Code's code command. Created {target}.\n"
            "In VS Code, open the Extensions view, choose ... > Install from VSIX, and select it."
        )
    with tempfile.TemporaryDirectory() as directory:
        target = build_vsix(Path(directory))
        done = subprocess.run([command, "--install-extension", str(target), "--force"])
    if done.returncode:
        sys.exit(done.returncode)
    print("Write from uzupy import * in a Python file, then press Control+Enter to run a block.")
