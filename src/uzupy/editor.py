"""同梱している VS Code 拡張を組み立てて入れる。"""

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
FILES = ("package.json", "extension.js", "environment.js", "session.js", "blocks.js")

_TYPES = """<?xml version="1.0" encoding="utf-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension=".json" ContentType="application/json" />
  <Default Extension=".js" ContentType="application/javascript" />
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
  </Metadata>
  <Installation><InstallationTarget Id="Microsoft.VisualStudio.Code" /></Installation>
  <Dependencies />
  <Assets>
    <Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true" />
  </Assets>
</PackageManifest>
"""


def build_vsix(directory: Path) -> Path:
    """拡張を directory/uzupy-<version>.vsix にまとめる。"""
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
        for name in FILES:
            z.writestr(f"extension/{name}", (SOURCE / name).read_bytes())
    return target


def find_code() -> str | None:
    """VS Code の code コマンド。PATH に無ければ Mac の標準の場所も見る。"""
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
            f"VS Code の code コマンドが見つかりません。{target} を作りました。\n"
            "VS Code の拡張機能ビューの「…」→「VSIX からのインストール」で選んでください。"
        )
    with tempfile.TemporaryDirectory() as directory:
        target = build_vsix(Path(directory))
        done = subprocess.run([command, "--install-extension", str(target), "--force"])
    if done.returncode:
        sys.exit(done.returncode)
    print("Python のファイルに from uzupy import * と書き、Control+Enter で実行できます。")
