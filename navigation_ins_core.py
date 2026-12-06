import numpy as np

def simulate_ins_navigation():
    # Параметры миссии МК-1
    time_steps = 60          # Время автономного полета (60 секунд)
    true_velocity = 1.5      # Реальная скорость бота относительно цели (м/с)
    
    # Параметры погрешности датчиков БИНС (КЭМС-акселерометра)
    bias_drift_per_sec = 0.02 # Дрейф ошибки акселерометра (2 см/с² каждый шаг)
    
    # Накопители данных
    estimated_position = 0.0
    true_position = 0.0
    current_error_velocity = 0.0
    
    print("==================================================")
    print("     PROJECT MK-1: INS NAVIGATION & CALIBRATION   ")
    print("==================================================")
    print(f"True Tug Velocity: {true_velocity} m/s | Drift: {bias_drift_per_sec*100} cm/s²")
    print("--------------------------------------------------")
    print("Timeline of inertial drift inside the debris cloud:")
    
    for t in range(1, time_steps + 1):
        # Реальное положение дел
        true_position += true_velocity
        
        # Накопление ошибки инерциальной системы в темноте
        current_error_velocity += bias_drift_per_sec * np.random.choice([-1, 1])
        estimated_position += (true_velocity + current_error_velocity)
        
        # Раз в 30 секунд астрокорректор ловит звезду сквозь просвет в обломках
        if t == 30:
            abs_error_before = abs(estimated_position - true_position)
            print(f"[T+{t:02d}s] INS Error accumulated: {abs_error_before:.2f} meters.")
            print("✨ [ASTRO-CORRECTOR FLASH] - Star lock acquired. Resetting INS drift...")
            # Калибровка: сброс накопленной ошибки
            estimated_position = true_position
            current_error_velocity = 0.0
            
    final_error = abs(estimated_position - true_position)
    print("--------------------------------------------------")
    print(f"Final Position Absolute Error at T+60s: {final_error:.3f} meters")
    print("==================================================")
    print("VERDICT:")
    if final_error < 0.5:
        print("SUCCESS! Hybrid INS/Astro navigation maintains docking tolerance.")
    else:
        print("WARNING: Navigation drift too high. Increase star-lock polling frequency.")

if __name__ == "__main__":
    simulate_ins_navigation()
