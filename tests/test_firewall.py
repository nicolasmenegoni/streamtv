import pytest

from streamtv_app import firewall
from streamtv_app.firewall import RULE_NAME, build_firewall_command, build_firewall_script


def test_firewall_command_allows_configured_tcp_port():
    command = build_firewall_command(8080, powershell_path="C:/PowerShell/powershell.exe")
    joined = " ".join(command)

    assert command[0] == "C:/PowerShell/powershell.exe"
    assert "C:/PowerShell/powershell.exe" in command
    assert RULE_NAME in joined
    assert "localport=8080" in joined
    assert "dir=in" in joined
    assert "action=allow" in joined
    assert "protocol=TCP" in joined


def test_firewall_script_escapes_rule_name(monkeypatch):
    monkeypatch.setattr(firewall, "RULE_NAME", "StreamTV Local's")

    assert "name='StreamTV Local''s'" in build_firewall_script(8080)


def test_build_firewall_command_reports_missing_powershell(monkeypatch):
    monkeypatch.setattr(firewall.shutil, "which", lambda _executable: None)
    monkeypatch.setattr(firewall.Path, "exists", lambda _path: False)

    with pytest.raises(RuntimeError, match="PowerShell"):
        build_firewall_command(8080)
