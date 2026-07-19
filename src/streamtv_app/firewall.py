from __future__ import annotations

import platform
import subprocess

RULE_NAME = "StreamTV Local"


def is_windows() -> bool:
    return platform.system() == "Windows"


def build_firewall_command(port: int) -> list[str]:
    script = (
        f"netsh advfirewall firewall delete rule name='{RULE_NAME}' | Out-Null; "
        f"netsh advfirewall firewall add rule name='{RULE_NAME}' "
        f"dir=in action=allow protocol=TCP localport={int(port)} profile=private,domain"
    )
    return [
        "powershell",
        "-NoProfile",
        "-ExecutionPolicy",
        "Bypass",
        "-Command",
        "Start-Process",
        "powershell",
        "-Verb",
        "RunAs",
        "-ArgumentList",
        f"'-NoProfile -ExecutionPolicy Bypass -Command \"{script}\"'",
    ]


def request_firewall_rule(port: int) -> None:
    if not is_windows():
        raise RuntimeError("A liberação automática do firewall só está disponível no Windows.")
    subprocess.Popen(build_firewall_command(port))
