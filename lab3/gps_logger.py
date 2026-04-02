import argparse
import time
import math
import random
from datetime import datetime


class GPSLogger:
    def __init__(self, log_file):
        self.log_file = log_file
        # Початкові координати (Київ)
        self.lat = 50.4501
        self.lon = 30.5234
        self.speed = 45.0
        self.heading = 120.0
        self.simulation_mode = True

        print(f"GPS Logger started. Writing to '{self.log_file}' every second...")
        print("Mode: SIMULATION (Python fallback)")
        print("Press Ctrl+C to stop.\n")

    def simulate_movement(self):
        dt = 1.0 / 3600.0
        bearing_rad = math.radians(self.heading)
        distance_km = self.speed * dt

        self.lat += (distance_km / 111.0) * math.cos(bearing_rad)
        self.lon += (distance_km / (111.0 * math.cos(math.radians(self.lat)))) * math.sin(bearing_rad)

        self.speed = max(0.0, min(120.0, self.speed + random.uniform(-2.0, 4.0)))
        self.heading += random.uniform(-5.0, 5.0)

        if self.heading < 0:
            self.heading += 360
        elif self.heading >= 360:
            self.heading -= 360

    def write_to_log(self):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        record = f"{timestamp}, Lat: {self.lat:.4f}, Lon: {self.lon:.4f}, Speed: {int(self.speed)} km/h, Course: {int(self.heading)}°"

        with open(self.log_file, "a", encoding="utf-8") as file:
            file.write(record + "\n")

        print(f"[SIM] Logged: {record}")

    def run(self):
        try:
            while True:
                self.simulate_movement()
                self.write_to_log()
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nStopped.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="GPS Logger")
    parser.add_argument("-o", "--output", default="gps_log.txt", help="Output file (default: gps_log.txt)")
    args = parser.parse_args()

    logger = GPSLogger(args.output)
    logger.run()