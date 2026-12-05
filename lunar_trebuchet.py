import numpy as np

def calculate_lunar_launcher():
    G = 6.67430e-11       # Gravitational constant
    M_moon = 7.342e22     # Moon mass (kg)
    R_moon = 1737.4e3     # Moon radius (m)

    v_escape = np.sqrt(2 * G * M_moon / R_moon)  # ~2375 m/s
    R_arm = 150.0          # Rotor arm length (m)
    v_target = 2400.0      # Target velocity (m/s)

    omega = v_target / R_arm                    # Angular velocity (rad/s)
    rpm = (omega * 60) / (2 * np.pi)            # RPM
    centrifugal_acc = (v_target**2) / R_arm     # Centrifugal acceleration (m/s²)
    g_force = centrifugal_acc / 9.81            # G-Force

    print("==================================================")
    print("      PROJECT MK-1: LUNAR TREBUCHET LAUNCHER     ")
    print("==================================================")
    print(f"Lunar Escape Velocity (V2): {v_escape:.2f} m/s")
    print(f"Target Launch Velocity:     {v_target:.2f} m/s")
    print(f"Rotational Arm Length (R):  {R_arm:.1f} meters")
    print("--------------------------------------------------")
    print(f"Required Angular Velocity:  {omega:.2f} rad/s")
    print(f"Rotor Speed:                {rpm:.1f} RPM")
    print(f"Tip Centrifugal Load:       {g_force:.1f} G (Earth standard)")
    print("==================================================")

if __name__ == "__main__":
    calculate_lunar_launcher()
