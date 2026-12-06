import numpy as np

def calculate_fastener_stress():
    # Температурный градиент на стыке
    t_frame = 200.0       # Горячая сторона (°C)
    t_box = 30.0          # Холодная сторона (°C)
    delta_t = t_frame - t_box
    
    # Свойства титанового фитинга крепления (Ti-6Al-4V)
    alpha_ti = 8.6e-6     # Коэффициент теплового расширения (1/°C)
    e_modulus_ti = 113.8e9 # Модуль Юнга для титана (Па)
    yield_strength_ti = 880e6 # Предел текучести титана (Па), выше этого — резьбу сорвет
    
    # Расчет термического напряжения в зажатом фитинге
    # Стресс = alpha * E * delta_T
    thermal_stress_pa = alpha_ti * e_modulus_ti * delta_t
    thermal_stress_mpa = thermal_stress_pa / 1e6
    
    # Коэффициент запаса прочности крепления
    safety_factor = yield_strength_ti / thermal_stress_pa

    print("==================================================")
    print("    PROJECT MK-1: FASTENER THERMAL STRESS CORE    ")
    print("==================================================")
    print(f"Thermal Gradient (dT):     {delta_t:.1f} °C")
    print(f"Material:                  Titanium Alloy (Ti-6Al-4V)")
    print("--------------------------------------------------")
    print(f"Induced Thermal Stress:    {thermal_stress_mpa:.2f} MPa")
    print(f"Titanium Yield Strength:   {yield_strength_ti / 1e6:.1f} MPa")
    print(f"Mechanical Safety Factor:  {safety_factor:.2f}")
    print("==================================================")
    print("FASTENER INTEGRITY VERDICT:")
    if safety_factor > 2.0:
        print("SUCCESS! The rigid threaded joint completely absorbs")
        print("the thermal expansion gradient without stripping the threads.")
    else:
        print("WARNING: Thread failure risk! Use a sliding sleeve or flexible bellows.")

if __name__ == "__main__":
    calculate_fastener_stress()
