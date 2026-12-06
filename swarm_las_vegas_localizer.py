import numpy as np

def calculate_swarm_localization():
    # Виртуальные маркеры (ID ботов)
    bot_A_id = "MK1-MASTER-01"
    bot_B_id = "MK1-SLAVE-02"
    bot_C_id = "MK1-TARGET-03" # Бот в слепой зоне для звезд, но видимый для А и Б
    
    # Координаты опорных ботов А и Б (в метрах на локальном ландшафте роя)
    pos_A = np.array([0.0, 10.0])
    pos_B = np.array([10.0, 0.0])
    
    # Реальные (скрытые от внешних приборов) параметры Бота Ц
    true_pos_C = np.array([12.0, 12.0])
    true_vel_C = np.array([-0.5, 0.2]) # Скорость Бота Ц (м/с)
    
    # Симуляция работы маяков "Даллас/Лас-Вегас" (замер расстояний от А и Б до маркера Ц)
    dist_A_to_C = np.linalg.norm(true_pos_C - pos_A) + np.random.normal(0, 0.01)
    dist_B_to_C = np.linalg.norm(true_pos_C - pos_B) + np.random.normal(0, 0.01)
    
    # Математическая триангуляция (пересечение окружностей маяков)
    # Упрощенный алгоритм вычисления координат Бота Ц по двум дальностям
    x_est = (dist_A_to_C**2 - dist_B_to_C**2 + pos_B[0]**2) / (2 * pos_B[0])
    # Оценка координаты Y
    y_est = np.sqrt(abs(dist_A_to_C**2 - x_est**2))
    estimated_pos_C = np.array([x_est, y_est])
    
    # Вычисление относительной скорости по доплеровскому сдвигу маяков
    # (Симулируем шаг времени dt = 1 секунда для расчета дельты)
    dt = 1.0
    next_true_pos_C = true_pos_C + true_vel_C * dt
    next_dist_A = np.linalg.norm(next_true_pos_C - pos_A)
    
    # Скорость изменения расстояния (радиальная скорость маяка)
    radial_velocity_A = (next_dist_A - dist_A_to_C) / dt

    print("==================================================")
    print("    PROJECT MK-1: SWARM 'LAS VEGAS' LOCALIZER     ")
    print("==================================================")
    print(f"Anchor Node A ID: {bot_A_id} at {pos_A}")
    print(f"Anchor Node B ID: {bot_B_id} at {pos_B}")
    print(f"Tracking Marker:  {bot_C_id}")
    print("--------------------------------------------------")
    print(f"True Position C:      {true_pos_C}")
    print(f"Calculated Position:  {estimated_pos_C}")
    print(f"Radar Doppler Velocity relative to A: {radial_velocity_A:.3f} m/s")
    print("==================================================")
    print("SAS PROTOCOL STATUS:")
    
    pos_error = np.linalg.norm(estimated_pos_C - true_pos_C)
    if pos_error < 0.1:
        print(f"SUCCESS! Positional error is only {pos_error*100:.1f} cm.")
        print("SAS Protocol: Swarm network mesh lock is STABLE. Navigation shared.")
    else:
        print("SAS Alert: Tracking lost. Initiate emergency optical flash strobe.")

if __name__ == "__main__":
    calculate_swarm_localization()
