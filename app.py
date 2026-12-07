import sys
import webbrowser
import tkinter as tk
from tkinter import messagebox

import server_core

try:
    import segno
except ImportError:
    segno = None

APP_NAME = "Minecraft Classic - Local, Network & QR"
APP_VERSION = "1.1.0"
BACKGROUND = "#f4f4f4"
TEXT = "#1f1f1f"
MUTED = "#666666"
GREEN = "#1b5e20"
RED = "#b00020"
BLUE = "#1a5fb4"


class App:
    def __init__(self, root):
        self.root = root
        self.server = None
        self.thread = None
        self.context = None
        self.local_url = None
        self.lan_url = None
        self.current_url = None
        self.startup_error = None

        self.root.title(f"{APP_NAME} v{APP_VERSION}")
        self.root.geometry("560x820")
        self.root.minsize(540, 780)
        self.root.configure(bg=BACKGROUND)

        try:
            self.context = server_core.build_context()
        except Exception as error:
            self.startup_error = str(error)

        self.build_ui()
        if self.startup_error:
            self.set_status(f"Game files not found: {self.startup_error}", RED)

    def build_ui(self):
        main = tk.Frame(self.root, padx=20, pady=16, bg=BACKGROUND)
        main.pack(fill="both", expand=True)

        tk.Label(
            main,
            text="Minecraft Classic",
            font=("Helvetica", 22, "bold"),
            fg=TEXT,
            bg=BACKGROUND,
        ).pack(anchor="w")

        tk.Label(
            main,
            text=f"Local, Network & QR Edition · v{APP_VERSION}",
            font=("Helvetica", 11),
            fg=MUTED,
            bg=BACKGROUND,
        ).pack(anchor="w", pady=(0, 14))

        status_frame = tk.Frame(main, bg="#ffffff", highlightthickness=1, highlightbackground="#dddddd")
        status_frame.pack(fill="x", pady=(0, 12))

        self.status_label = tk.Label(
            status_frame,
            text="Status: Stopped",
            font=("Helvetica", 15, "bold"),
            fg=RED,
            bg="#ffffff",
            anchor="w",
            padx=12,
            pady=10,
        )
        self.status_label.pack(fill="x")

        self.mode_label = tk.Label(
            status_frame,
            text="Mode: not running",
            font=("Helvetica", 11),
            fg=MUTED,
            bg="#ffffff",
            anchor="w",
            padx=12,
        )
        self.mode_label.pack(fill="x", pady=(0, 10))

        links_frame = tk.Frame(main, bg=BACKGROUND)
        links_frame.pack(fill="x", pady=(0, 12))

        tk.Label(
            links_frame,
            text="This PC",
            font=("Helvetica", 11, "bold"),
            fg=TEXT,
            bg=BACKGROUND,
        ).grid(row=0, column=0, sticky="w", pady=(0, 4))

        self.local_link = tk.Label(
            links_frame,
            text="Not running",
            font=("Helvetica", 12),
            fg=BLUE,
            bg=BACKGROUND,
            cursor="hand2",
            anchor="w",
        )
        self.local_link.grid(row=0, column=1, sticky="w", padx=(12, 0), pady=(0, 4))
        self.local_link.bind("<Button-1>", lambda event: self.open_url(self.local_url))

        tk.Label(
            links_frame,
            text="Network",
            font=("Helvetica", 11, "bold"),
            fg=TEXT,
            bg=BACKGROUND,
        ).grid(row=1, column=0, sticky="w")

        self.network_link = tk.Label(
            links_frame,
            text="Not running",
            font=("Helvetica", 12),
            fg=BLUE,
            bg=BACKGROUND,
            cursor="hand2",
            anchor="w",
        )
        self.network_link.grid(row=1, column=1, sticky="w", padx=(12, 0))
        self.network_link.bind("<Button-1>", lambda event: self.open_url(self.lan_url))

        qr_frame = tk.LabelFrame(
            main,
            text="Scan to join the local network",
            font=("Helvetica", 11, "bold"),
            fg=TEXT,
            bg=BACKGROUND,
            bd=1,
            relief="solid",
            padx=10,
            pady=10,
        )
        qr_frame.pack(fill="x", pady=(0, 12))

        self.qr_canvas = tk.Canvas(
            qr_frame,
            width=240,
            height=240,
            bg="#ffffff",
            highlightthickness=1,
            highlightbackground="#dddddd",
        )
        self.qr_canvas.pack(pady=(0, 6))

        self.qr_status = tk.Label(
            qr_frame,
            text="Start network mode to show a QR code.",
            font=("Helvetica", 10),
            fg=MUTED,
            bg=BACKGROUND,
        )
        self.qr_status.pack()

        self.draw_qr(None)

        buttons = tk.Frame(main, bg=BACKGROUND)
        buttons.pack(fill="x", pady=(0, 10))

        self.start_local_button = tk.Button(
            buttons,
            text="Start for this PC only",
            font=("Helvetica", 12),
            command=lambda: self.start_server("127.0.0.1"),
        )
        self.start_local_button.pack(fill="x", pady=(0, 6))

        self.start_network_button = tk.Button(
            buttons,
            text="Start for the whole network",
            font=("Helvetica", 13, "bold"),
            bg=GREEN,
            fg="white",
            activebackground="#124116",
            activeforeground="white",
            command=lambda: self.start_server("0.0.0.0"),
        )
        self.start_network_button.pack(fill="x", pady=(0, 6))

        self.stop_button = tk.Button(
            buttons,
            text="Stop server",
            font=("Helvetica", 12),
            command=self.stop_server,
            state="disabled",
        )
        self.stop_button.pack(fill="x")

        tools = tk.Frame(main, bg=BACKGROUND)
        tools.pack(fill="x", pady=(0, 10))

        self.open_button = tk.Button(
            tools,
            text="Open in browser",
            font=("Helvetica", 11),
            command=self.open_browser,
        )
        self.open_button.pack(side="left", fill="x", expand=True, padx=(0, 5))

        self.copy_button = tk.Button(
            tools,
            text="Copy network link",
            font=("Helvetica", 11),
            command=self.copy_network_link,
        )
        self.copy_button.pack(side="left", fill="x", expand=True, padx=(5, 0))

        note = (
            "Other devices must be on the same Wi-Fi or LAN. Allow the app through "
            "your firewall when asked. Do not expose this to the internet. Each "
            "device plays its own singleplayer world."
        )
        tk.Label(
            main,
            text=note,
            font=("Helvetica", 10),
            fg=MUTED,
            bg=BACKGROUND,
            wraplength=500,
            justify="left",
        ).pack(fill="x", pady=(0, 8))

        self.footer = tk.Label(
            main,
            text="Ready.",
            font=("Helvetica", 10),
            fg=MUTED,
            bg=BACKGROUND,
            anchor="w",
        )
        self.footer.pack(fill="x")

    def set_status(self, text, color=MUTED):
        self.footer.config(text=text, fg=color)

    def set_running(self, running):
        self.stop_button.config(state="normal" if running else "disabled")

    def start_server(self, host):
        if self.context is None:
            messagebox.showerror(
                "Game files not found",
                self.startup_error or "The game files could not be loaded.",
            )
            return

        if self.server is not None:
            self.stop_server()

        self.set_status("Starting server...", MUTED)
        self.root.update_idletasks()

        server = None
        port = 8123
        last_error = None

        while port <= 8200:
            try:
                server = server_core.create_game_server(host, port, self.context)
                break
            except OSError as error:
                last_error = error
                port += 1

        if server is None:
            messagebox.showerror(
                "Could not start the server",
                f"Tried ports 8123 to 8200.\n\n{last_error}",
            )
            self.set_status("Could not start the server.", RED)
            return

        self.thread = server_core.serve_in_thread(server)
        self.server = server

        self.local_url = f"http://127.0.0.1:{port}/"
        self.lan_url = (
            f"http://{server_core.get_lan_ip()}:{port}/" if host == "0.0.0.0" else None
        )
        self.current_url = self.lan_url or self.local_url

        self.local_link.config(text=self.local_url)
        self.network_link.config(text=self.lan_url or "Not running")

        if host == "0.0.0.0":
            self.status_label.config(text="Status: Online for the local network", fg=GREEN)
            self.mode_label.config(text=f"Mode: whole network on port {port}")
            self.set_status(f"Running at {self.lan_url}", GREEN)
        else:
            self.status_label.config(text="Status: Running on this PC", fg=GREEN)
            self.mode_label.config(text=f"Mode: this PC only on port {port}")
            self.set_status(f"Running at {self.local_url}", GREEN)

        self.draw_qr(self.lan_url)
        self.set_running(True)

    def stop_server(self):
        if self.server is None:
            return

        self.set_status("Stopping server...", MUTED)
        self.root.update_idletasks()

        server_core.stop_game_server(self.server)
        self.server = None
        self.thread = None
        self.local_url = None
        self.lan_url = None
        self.current_url = None

        self.status_label.config(text="Status: Stopped", fg=RED)
        self.mode_label.config(text="Mode: not running")
        self.local_link.config(text="Not running")
        self.network_link.config(text="Not running")
        self.draw_qr(None)
        self.set_running(False)
        self.set_status("Stopped.", MUTED)

    def draw_qr(self, url):
        self.qr_canvas.delete("all")

        if not url:
            self.qr_canvas.create_text(
                120,
                120,
                text="Start network mode\nto show a QR code",
                fill=MUTED,
                font=("Helvetica", 12),
                justify="center",
            )
            self.qr_status.config(text="Start network mode to show a QR code.")
            return

        if segno is None:
            self.qr_canvas.create_text(
                120,
                120,
                text="QR code needs segno.\nSee requirements.txt.",
                fill=MUTED,
                font=("Helvetica", 11),
                justify="center",
            )
            self.qr_status.config(text="Install segno to show a QR code.")
            return

        qr = segno.make(url, error="m")
        matrix = qr.matrix
        modules = len(matrix)
        border = 4
        total = modules + border * 2
        cell = max(1, 240 // total)
        size = cell * total
        offset = (240 - size) // 2

        for y, row in enumerate(matrix):
            x = 0
            while x < modules:
                if row[x]:
                    start = x
                    while x < modules and row[x]:
                        x += 1
                    self.qr_canvas.create_rectangle(
                        offset + (border + start) * cell,
                        offset + (border + y) * cell,
                        offset + (border + x) * cell,
                        offset + (border + y + 1) * cell,
                        fill="black",
                        outline="black",
                    )
                else:
                    x += 1

        self.qr_status.config(text="Scan this with a phone on the same Wi-Fi or LAN.")

    def open_url(self, url):
        if url:
            webbrowser.open(url)
        else:
            messagebox.showinfo("Not running", "Start the server first.")

    def open_browser(self):
        self.open_url(self.current_url)

    def copy_network_link(self):
        if not self.lan_url:
            messagebox.showinfo("Network mode is not running", "Start for the whole network first.")
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(self.lan_url)
        self.set_status("Copied the network link.", GREEN)

    def on_close(self):
        self.stop_server()
        self.root.destroy()


def run_smoke_test():
    root = tk.Tk()
    root.withdraw()
    app = App(root)
    if app.context is None:
        raise SystemExit(f"Game files not found: {app.startup_error}")
    app.start_server("0.0.0.0")
    root.update()
    if app.server is None:
        raise SystemExit("Server did not start")
    if not app.lan_url:
        raise SystemExit("Network URL was not created")
    app.stop_server()
    root.update()
    root.destroy()
    print("Smoke test OK")


def main():
    if "--smoke-test" in sys.argv:
        run_smoke_test()
        return

    root = tk.Tk()
    app = App(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()


if __name__ == "__main__":
    main()
