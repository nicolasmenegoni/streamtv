import pytest

pytest.importorskip("PIL")

from PIL import Image

from streamtv_app import capture
from streamtv_app.settings import Settings


class BrokenCapture(capture.ScreenCapture):
    def __init__(self):
        self.closed = False

    def grab(self):
        raise ModuleNotFoundError("No module named 'cv2'")

    def close(self):
        self.closed = True


class WorkingCapture(capture.ScreenCapture):
    def grab(self):
        return Image.new("RGB", (2, 2), "black")


def test_auto_capture_falls_back_when_dxcam_grab_fails(monkeypatch):
    broken = BrokenCapture()
    monkeypatch.setattr(capture, "DxCamCapture", lambda settings: broken)
    monkeypatch.setattr(capture, "MssCapture", lambda settings: WorkingCapture())

    auto_capture = capture.AutoCapture(Settings())

    assert auto_capture.grab().size == (2, 2)
    assert broken.closed is True
