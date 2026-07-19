from __future__ import annotations

import time
from abc import ABC, abstractmethod
from collections.abc import Iterator
from io import BytesIO

from PIL import Image

from .settings import Settings

BOUNDARY = b"frame"


class ScreenCapture(ABC):
    @abstractmethod
    def grab(self) -> Image.Image:
        """Capture one screen frame as an RGB Pillow image."""

    def close(self) -> None:
        """Release capture resources."""
        return None


class MssCapture(ScreenCapture):
    def __init__(self, settings: Settings):
        import mss

        self._mss = mss.mss()
        monitors = self._mss.monitors
        monitor_index = settings.monitor if settings.monitor < len(monitors) else 1
        self._monitor = monitors[monitor_index]

    def grab(self) -> Image.Image:
        shot = self._mss.grab(self._monitor)
        return Image.frombytes("RGB", shot.size, shot.bgra, "raw", "BGRX")

    def close(self) -> None:
        self._mss.close()


class DxCamCapture(ScreenCapture):
    def __init__(self, settings: Settings):
        import dxcam

        output_idx = max(settings.monitor - 1, 0)
        self._camera = dxcam.create(output_idx=output_idx, output_color="RGB")
        if self._camera is None:
            raise RuntimeError("dxcam não conseguiu iniciar a captura")

    def grab(self) -> Image.Image:
        frame = self._camera.grab()
        if frame is None:
            time.sleep(0.005)
            frame = self._camera.grab()
        if frame is None:
            raise RuntimeError("frame indisponível")
        return Image.fromarray(frame, "RGB")

    def close(self) -> None:
        self._camera.release()


class AutoCapture(ScreenCapture):
    """Prefer dxcam, but switch to MSS if dxcam fails while grabbing frames."""

    def __init__(self, settings: Settings):
        self._settings = settings
        self._capture: ScreenCapture = self._create_preferred_capture()

    def _create_preferred_capture(self) -> ScreenCapture:
        try:
            return DxCamCapture(self._settings)
        except Exception:
            return MssCapture(self._settings)

    def grab(self) -> Image.Image:
        try:
            return self._capture.grab()
        except Exception:
            self._capture.close()
            self._capture = MssCapture(self._settings)
            return self._capture.grab()

    def close(self) -> None:
        self._capture.close()


def create_capture(settings: Settings) -> ScreenCapture:
    if settings.capture_backend == "dxcam":
        return DxCamCapture(settings)
    if settings.capture_backend == "mss":
        return MssCapture(settings)
    return AutoCapture(settings)


def encode_jpeg(image: Image.Image, settings: Settings) -> bytes:
    if image.size != (settings.width, settings.height):
        image = image.resize((settings.width, settings.height), Image.Resampling.BILINEAR)
    buffer = BytesIO()
    image.save(buffer, format="JPEG", quality=settings.quality, optimize=False)
    return buffer.getvalue()


def mjpeg_frames(settings: Settings) -> Iterator[bytes]:
    capture = create_capture(settings)
    frame_interval = 1 / settings.fps
    try:
        while True:
            start = time.perf_counter()
            try:
                payload = encode_jpeg(capture.grab(), settings)
            except Exception:
                time.sleep(0.25)
                continue
            yield (
                b"--" + BOUNDARY + b"\r\n"
                b"Content-Type: image/jpeg\r\n"
                b"Cache-Control: no-store\r\n"
                b"Content-Length: " + str(len(payload)).encode("ascii") + b"\r\n\r\n"
                + payload + b"\r\n"
            )
            elapsed = time.perf_counter() - start
            if elapsed < frame_interval:
                time.sleep(frame_interval - elapsed)
    finally:
        capture.close()
