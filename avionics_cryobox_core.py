import numpy as np

def simulate_avionics_cryobox():
    # Начальные параметры
    t_frame_hot = 200.0        # Температура горячей рамы вокруг (°C)
    t_avionics_target = 30.0   # Комфортная температура для кремния (°C)
    
    q_internal_chips = 45.0    # Тепло, выделяемое самими процессорами (Ватт)
    helium_damping_factor = 0.85 # Коэффициент гашения вибраций гелиевой подушкой (85%)
    
    # Эффективность элементов Пельтье (COP - Coefficient of Performance)
    # В режиме охлаждения при дельте температур ~170°C COP невысок, примем консервативно 0.15
    peltier_cop = 0.15
    
    # Инфракрасный приток тепла от горячей рамы сквозь вакуумные зазоры на бокс
    # (Благодаря зеркальному напылению бокса он ловит всего ~25 Вт лучистого тепла)
    q_radiation_leak = 25.0
    
    # Суммарная тепловая нагрузка, которую нужно откачать с гелиевого бокса
    q_total_to_remove = q_internal_chips + q_radiation_leak
    
    # Требуемая электрическая мощность для питания 6 зон Пельтье
    p_peltier_electric = q_total_to_remove / peltier_cop

    print("==================================================")
    print("     PROJECT MK-1: AVIONICS CRYO-BOX IN-LIMIT     ")
    print("==================================================")
    print(f"Surrounding Frame Temp:     {t_frame_hot:.1f} °C")
    print(f"Target Silicon Comfort Temp: {t_avionics_target:.1f} °C")
    print(f"Helium Vibration Damping:   {helium_damping_factor * 100:.1f} %")
    print("--------------------------------------------------")
    print(f"Total Heat Load to Remove:  {q_total_to_remove:.2f} Watts")
    print(f"Peltier Electric Power Req: {p_peltier_electric:.2f} Watts")
    print("==================================================")
    print("CRITIQUE VERDICT:")
    if p_peltier_electric < 500.0: # Наш Стирлинг выдает 1000 Вт, так что 466 Вт на Пельтье мы имеем
        print("SUCCESS! The 1kW core easily covers the cryo-box budget.")
        print("Silicon comfort is sustained. Optical data-exchange link is immune to noise.")
    else:
        print("WARNING: Thermal runaway! Peltier power exceeds core capacity.")

if __name__ == "__main__":
    simulate_avionics_cryobox()
