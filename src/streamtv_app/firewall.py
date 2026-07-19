from __future__ import annotations

import platform
import shutil
import subprocess
from pathlib import Path

RULE_NAME = "StreamTV Local"


def is_windows() -> bool:
    return platform.system() == "Windows"


def _quote_powershell(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _find_powershell() -> str:
    for executable in ("powershell.exe", "powershell", "pwsh.exe", "pwsh"):
        path = shutil.which(executable)
        if path:
            return path

    system_root = Path("C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe")
    if system_root.exists():
        return str(system_root)

    raise RuntimeError(
        "Não foi possível encontrar o PowerShell para criar a regra do firewall."
    )


def build_firewall_script(port: int) -> str:
    return (
        "netsh advfirewall firewall delete rule "
        f"name={_quote_powershell(RULE_NAME)} | Out-Null; "
        "netsh advfirewall firewall add rule "
        f"name={_quote_powershell(RULE_NAME)} "
        f"dir=in action=allow protocol=TCP localport={int(port)} profile=private,domain"
    )


def build_firewall_command(port: int, powershell_path: str | None = None) -> list[str]:
    powershell = powershell_path or _find_powershell()
    script = build_firewall_script(port)
    return [
        powershell,
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        "Start-Process",
        powershell,
        "-Verb",
        "RunAs",
        "-ArgumentList",
        f"'-NoProfile -ExecutionPolicy Bypass -Command \"{script}\"'",
    ]


def request_firewall_rule(port: int) -> None:
    if not is_windows():
        raise RuntimeError("A liberação automática do firewall só está disponível no Windows.")
    subprocess.Popen(build_firewall_command(port))
