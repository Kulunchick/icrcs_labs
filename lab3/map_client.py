import customtkinter as ctk
import tkintermapview
import socket
import threading
import re
import time

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class ModernDashboardApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("GPS Telemetry Dashboard")
        self.geometry("1100x750")
        self.minsize(900, 600)
        self.configure(fg_color="#f0f2f5")

        self.grid_rowconfigure(0, weight=0)  # Хедер
        self.grid_rowconfigure(1, weight=1)  # Карта
        self.grid_rowconfigure(2, weight=0)  # Логи
        self.grid_columnconfigure(0, weight=1)

        # ==========================================
        # 1. ВЕРХНЯ ПАНЕЛЬ (Діагностика та Метрики)
        # ==========================================
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))
        self.header_frame.grid_columnconfigure((1, 2, 3, 4), weight=1)

        # Статус підключення
        self.status_btn = ctk.CTkButton(self.header_frame, text="Connecting...",
                                        fg_color="#ff4c4c", text_color="white",
                                        state="disabled", font=("Segoe UI", 14, "bold"))
        self.status_btn.grid(row=0, column=0, sticky="w", padx=(0, 10))

        # Картки з даними
        self.lat_var = ctk.StringVar(value="Lat: --")
        self.lon_var = ctk.StringVar(value="Lon: --")
        self.speed_var = ctk.StringVar(value="Speed: 0 km/h")
        self.course_var = ctk.StringVar(value="Course: --°")

        self.create_metric_card(self.header_frame, self.lat_var, 1)
        self.create_metric_card(self.header_frame, self.lon_var, 2)
        self.create_metric_card(self.header_frame, self.speed_var, 3, highlight=True)
        self.create_metric_card(self.header_frame, self.course_var, 4)

        # ==========================================
        # 2. ЦЕНТРАЛЬНА ЧАСТИНА (Карта)
        # ==========================================
        self.map_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="white")
        self.map_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=10)
        self.map_frame.pack_propagate(False)

        self.map_widget = tkintermapview.TkinterMapView(self.map_frame, corner_radius=15)
        self.map_widget.pack(fill="both", expand=True, padx=5, pady=5)

        self.map_widget.set_position(50.4501, 30.5234)
        self.map_widget.set_zoom(14)
        self.marker = self.map_widget.set_marker(50.4501, 30.5234, text="Tracker")

        # ==========================================
        # 3. НИЖНЯ ПАНЕЛЬ (Логи)
        # ==========================================
        self.log_frame = ctk.CTkFrame(self, height=150, corner_radius=15, fg_color="white")
        self.log_frame.grid(row=2, column=0, sticky="ew", padx=20, pady=(10, 20))
        self.log_frame.grid_propagate(False)

        self.log_label = ctk.CTkLabel(self.log_frame, text="Network Logs", font=("Segoe UI", 12, "bold"),
                                      text_color="gray30")
        self.log_label.pack(anchor="w", padx=15, pady=(10, 0))

        self.log_area = ctk.CTkTextbox(self.log_frame, font=("Consolas", 11), fg_color="#f8f9fa",
                                       text_color="gray20", border_spacing=10, height=100)
        self.log_area.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.log_area.configure(state="disabled")

        # ==========================================
        # Мережева логіка
        # ==========================================
        self.host = '127.0.0.1'
        self.port = 5555
        self.running = True

        self.lat_re = re.compile(r"Lat:\s*([-\d.]+)")
        self.lon_re = re.compile(r"Lon:\s*([-\d.]+)")
        self.speed_re = re.compile(r"Speed:\s*(\d+)")
        self.course_re = re.compile(r"Course:\s*(\d+)")

        threading.Thread(target=self.tcp_listener, daemon=True).start()

    def create_metric_card(self, parent, text_var, col, highlight=False):
        """Створює акуратну картку для показника"""
        bg_color = "#e6f4ea" if highlight else "white"
        text_color = "#137333" if highlight else "black"

        card = ctk.CTkFrame(parent, fg_color=bg_color, corner_radius=8, border_width=1, border_color="#dce1e6")
        card.grid(row=0, column=col, sticky="ew", padx=5)

        lbl = ctk.CTkLabel(card, textvariable=text_var, font=("Segoe UI", 14, "bold"), text_color=text_color)
        lbl.pack(pady=8, padx=15)

    def tcp_listener(self):
        while self.running:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.connect((self.host, self.port))
                    self.after(0, self.update_status, f"Connected to {self.port}", "#28a745")

                    while self.running:
                        data = s.recv(1024)
                        if not data:
                            break

                        lines = data.decode('utf-8').split('\n')
                        for line in lines:
                            if line.strip():
                                self.after(0, self.process_line, line.strip())

            except ConnectionRefusedError:
                self.after(0, self.update_status, "Offline - Retrying...", "#ff4c4c")
                time.sleep(3)
            except Exception:
                time.sleep(1)

    def update_status(self, text, color):
        self.status_btn.configure(text=text, fg_color=color)

    def process_line(self, line):
        self.log_area.configure(state="normal")
        self.log_area.insert("end", line + "\n")
        self.log_area.see("end")
        self.log_area.configure(state="disabled")

        lat_m = self.lat_re.search(line)
        lon_m = self.lon_re.search(line)
        speed_m = self.speed_re.search(line)
        course_m = self.course_re.search(line)

        if lat_m and lon_m:
            lat = float(lat_m.group(1))
            lon = float(lon_m.group(1))
            speed = speed_m.group(1) if speed_m else "0"
            course = course_m.group(1) if course_m else "0"

            # Оновлюємо картки
            self.lat_var.set(f"Lat: {lat}")
            self.lon_var.set(f"Lon: {lon}")
            self.speed_var.set(f"Speed: {speed} km/h")
            self.course_var.set(f"Course: {course}°")

            # Рухаємо маркер
            self.marker.set_position(lat, lon)
            self.map_widget.set_position(lat, lon)

    def on_closing(self):
        self.running = False
        self.destroy()


if __name__ == "__main__":
    app = ModernDashboardApp()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()