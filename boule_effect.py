import numpy as np

def simulate_boule_effect():
    # Параметры посылки с Луны
    m_cargo = 10000.0     # Масса контейнера с титаном (10 тонн)
    v_relative = 1500.0   # Относительная скорость встречи с сетью МК-1 (м/с)
    
    # Начальная кинетическая энергия посылки
    e_kinetic = 0.5 * m_cargo * (v_relative ** 2) # Джоули (J)
    
    # Параметры улавливающей сети МК-1 (Эффект Буль)
    num_tugs = 4          # Количество ботов, растягивающих сеть
    braking_distance = 500.0 # Дистанция плавного торможения тросами (метров)
    
    # 1. Расчет требуемого постоянного замедления (ускорения торможения)
    # v^2 = 2 * a * S  =>  a = v^2 / (2 * S)
    a_deceleration = (v_relative ** 2) / (2 * braking_distance)
    g_force = a_deceleration / 9.81
    
    # 2. Суммарная сила затормаживания груза (F = m * a)
    f_total_newtons = m_cargo * a_deceleration
    
    # 3. Распределение нагрузки на каждый трос/бот МК-1
    f_per_tug = f_total_newtons / num_tugs
    tethers_safety_margin = 3.0
    required_tether_strength_kn = (f_per_tug / 1000.0) * tethers_safety_margin

    print("==================================================")
    print("        PROJECT MK-1: THE BOULE EFFECT SYSTEM     ")
    print("==================================================")
    print(f"Incoming Cargo Mass:         {m_cargo/1000:.1f} tons")
    print(f"Relative Collision Velocity: {v_relative:.1f} m/s (~{v_relative*3.6:.0f} km/h)")
    print(f"Design Damping Distance:     {braking_distance:.1f} meters")
    print("--------------------------------------------------")
    print(f"Required Deceleration:       {a_deceleration:.2f} m/s² ({g_force:.1f} G)")
    print(f"Total Damping Force:         {f_total_newtons/1000:.1f} kN")
    print(f"Tension per Swarm Node (4x): {f_per_tug/1000:.1f} kN")
    print(f"Required Tether Ultimate Load (SF=3): {required_tether_strength_kn:.1f} kN")
    print("==================================================")
    print("VERDICT:")
    # Современный углеродный трос диаметром 15-20 мм держит до 1500-2000 кН
    if required_tether_strength_kn < 2000.0:
        print("SUCCESS! Standard carbon-nanotube tethers can handle")
        print(f"the {g_force:.1f}G 'Boule Effect' braking window dynamically.")
    else:
        print("WARNING: Force exceeds material limits. Increase braking distance.")

if __name__ == "__main__":
    simulate_boule_effect()
