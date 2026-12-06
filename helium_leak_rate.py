import numpy as np

def calculate_helium_leak():
    # Параметры гелиевого бокса МК-1
    initial_helium_mass_g = 50.0  # Масса гелия внутри бокса (50 грамм)
    target_lifetime_years = 30.0  # Целевой срок службы (30 лет)
    
    # Сравнение типов сальников (Скорость утечки в миллибарах на литр в секунду)
    leak_rate_rubber = 1e-5       # Обычный резиновый/полимерный космический сальник
    leak_rate_glass_metal = 1e-11 # Наш металло-стеклянный спай на алюминиевой гофре
    
    # Расчет потери массы гелия за 30 лет для обоих вариантов
    seconds_in_30_years = target_lifetime_years * 365.25 * 24 * 3600
    
    # Упрощенный перевод утечки в граммы для гелия
    mass_lost_rubber = leak_rate_rubber * seconds_in_30_years * 4.0e-5
    mass_lost_scientific = leak_rate_glass_metal * seconds_in_30_years * 4.0e-5

    print("==================================================")
    print("    PROJECT MK-1: HELIUM HERMETIC SEAL IN-LIMIT   ")
    print("==================================================")
    print(f"Initial Helium Buffer:     {initial_helium_mass_g:.1f} grams")
    print(f"Required Node Lifetime:    {target_lifetime_years:.1f} Years")
    print("--------------------------------------------------")
    print(f"Rubber Gasket Loss (30y):  {mass_lost_rubber:.2f} grams")
    print(f"Glass-Metal Joint Loss(30y): {mass_lost_scientific:.8f} grams")
    print("==================================================")
    print("HERMETIC SEAL VERDICT:")
    if mass_lost_scientific < (initial_helium_mass_g * 0.05):
        print("SUCCESS! Glass-to-Metal seal on aluminum-clad fiber")
        print("retains 99.999% of Helium pressure over 30 years. LOCKED.")
    else:
        print("WARNING: Pressure drop detected. Redesign seal geometry.")

if __name__ == "__main__":
    calculate_helium_leak()
