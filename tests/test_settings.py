from streamtv_app.settings import Settings, load_settings, save_settings


def test_settings_clamp_limits_values():
    settings = Settings(
        port=1, width=1, height=1, fps=1, quality=1, monitor=-2, capture_backend="bad"
    )

    settings.clamp()

    assert settings.port == 1024
    assert settings.width == 320
    assert settings.height == 180
    assert settings.fps == 5
    assert settings.quality == 35
    assert settings.monitor == 1
    assert settings.capture_backend == "auto"


def test_settings_round_trip(tmp_path, monkeypatch):
    config_path = tmp_path / "settings.json"
    monkeypatch.setattr("streamtv_app.settings.CONFIG_DIR", tmp_path)
    monkeypatch.setattr("streamtv_app.settings.CONFIG_PATH", config_path)

    save_settings(Settings(port=9090, width=1920, height=1080, fps=60, quality=80))

    loaded = load_settings()
    assert loaded.port == 9090
    assert loaded.width == 1920
    assert loaded.height == 1080
    assert loaded.fps == 60
    assert loaded.quality == 80
