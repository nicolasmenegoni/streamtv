from streamtv_app.firewall import RULE_NAME, build_firewall_command


def test_firewall_command_allows_configured_tcp_port():
    command = build_firewall_command(8080)
    joined = " ".join(command)

    assert RULE_NAME in joined
    assert "localport=8080" in joined
    assert "dir=in" in joined
    assert "action=allow" in joined
    assert "protocol=TCP" in joined
