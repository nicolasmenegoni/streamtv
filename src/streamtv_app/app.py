from __future__ import annotations

import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

from .firewall import request_firewall_rule
from .server import StreamServer, get_lan_ip
from .settings import Settings, load_settings, save_settings


class StreamTvApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("StreamTV Local")
        self.resizable(False, False)
        self.settings = load_settings()
        self.server: StreamServer | None = None
        self.lan_ip = get_lan_ip()
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self._start_server()

    def _build_ui(self) -> None:
        pad = {"padx": 10, "pady": 6}
        main = ttk.Frame(self)
        main.grid(row=0, column=0, sticky="nsew", padx=12, pady=12)

        self.url_var = tk.StringVar(value=self._url())
        ttk.Label(main, text="Abra este endereço no navegador da TV:").grid(
            row=0, column=0, columnspan=2, sticky="w", **pad
        )
        ttk.Entry(main, textvariable=self.url_var, width=34, state="readonly").grid(
            row=1, column=0, sticky="ew", **pad
        )
        ttk.Button(main, text="Abrir local", command=lambda: webbrowser.open(self._url())).grid(
            row=1, column=1, **pad
        )
        ttk.Button(main, text="Liberar Firewall", command=self._allow_firewall).grid(
            row=2, column=0, columnspan=2, sticky="ew", **pad
        )

        self.width_var = tk.IntVar(value=self.settings.width)
        self.height_var = tk.IntVar(value=self.settings.height)
        self.fps_var = tk.IntVar(value=self.settings.fps)
        self.quality_var = tk.IntVar(value=self.settings.quality)
        self.port_var = tk.IntVar(value=self.settings.port)
        self.monitor_var = tk.IntVar(value=self.settings.monitor)
        self.backend_var = tk.StringVar(value=self.settings.capture_backend)

        fields = [
            ("Largura", self.width_var),
            ("Altura", self.height_var),
            ("FPS", self.fps_var),
            ("Qualidade JPEG", self.quality_var),
            ("Porta", self.port_var),
            ("Monitor", self.monitor_var),
        ]
        for row, (label, var) in enumerate(fields, start=3):
            ttk.Label(main, text=label).grid(row=row, column=0, sticky="w", **pad)
            ttk.Entry(main, textvariable=var, width=12).grid(row=row, column=1, sticky="w", **pad)

        ttk.Label(main, text="Captura").grid(row=9, column=0, sticky="w", **pad)
        ttk.Combobox(
            main,
            textvariable=self.backend_var,
            values=("auto", "dxcam", "mss"),
            width=10,
            state="readonly",
        ).grid(row=9, column=1, sticky="w", **pad)

        ttk.Button(main, text="Salvar e reiniciar transmissão", command=self._save_restart).grid(
            row=10, column=0, columnspan=2, sticky="ew", **pad
        )
        ttk.Label(
            main,
            text="Dica: 1280x720 / 30 FPS reduz atraso; 1920x1080 melhora nitidez.",
        ).grid(row=11, column=0, columnspan=2, sticky="w", **pad)

    def _url(self) -> str:
        return f"http://{self.lan_ip}:{self.settings.port}"

    def _read_settings(self) -> Settings:
        return Settings(
            port=self.port_var.get(),
            width=self.width_var.get(),
            height=self.height_var.get(),
            fps=self.fps_var.get(),
            quality=self.quality_var.get(),
            monitor=self.monitor_var.get(),
            capture_backend=self.backend_var.get(),
        ).clamp()

    def _start_server(self) -> None:
        self.server = StreamServer(lambda: self.settings)
        self.server.start()
        self.url_var.set(self._url())

    def _allow_firewall(self) -> None:
        try:
            request_firewall_rule(self.settings.port)
            messagebox.showinfo(
                "StreamTV Local",
                "Confirme o UAC do Windows. Depois teste novamente o endereço na TV.",
            )
        except Exception as exc:
            messagebox.showerror("StreamTV Local", f"Não foi possível liberar o firewall: {exc}")

    def _save_restart(self) -> None:
        try:
            self.settings = self._read_settings()
            save_settings(self.settings)
            if self.server:
                self.server.stop()
            self._start_server()
        except Exception as exc:
            messagebox.showerror("StreamTV Local", f"Não foi possível reiniciar: {exc}")

    def _on_close(self) -> None:
        if self.server:
            self.server.stop()
        self.destroy()


def main() -> None:
    app = StreamTvApp()
    app.mainloop()


if __name__ == "__main__":
    main()
