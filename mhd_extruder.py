import numpy as np

def simulate_mhd_extruder():
    # Физические параметры расплава алюминия
    density = 2375.0          # Плотность (кг/м³)
    surface_tension = 0.86    # Поверхностное натяжение (Н/м)
    target_strut_radius = 0.02 # Целевой радиус готового лонжерона (2 см)
    extrusion_velocity = 0.05 # Скорость вытягивания профиля (5 см в секунду)
    
    # Электромагнитные параметры фокусирующего кольца ботов МК-1
    magnetic_field_b = 0.04   # Магнитная индукция сопла (40 мТесла)
    mu_0 = 4 * np.pi * 1e-7   # Магнитная проницаемость вакуума
    
    # Расчет гидродинамического давления струи (давление за счет движения расплава)
    p_hydrodynamic = 0.5 * density * (extrusion_velocity ** 2)
    
    # Расчет капиллярного давления (стремление струи разбиться на капли)
    p_capillary = surface_tension / target_strut_radius
    
    # Суммарное внутреннее давление, которое нужно сдержать
    p_internal_total = p_hydrodynamic + p_capillary
    
    # Расчет внешнего магнитного давления сжатия (сопла Лоренца)
    p_magnetic_confinement = (magnetic_field_b ** 2) / (2 * mu_0)

    print("==================================================")
    print("      PROJECT MK-1: CONTACTLESS MHD EXTRUDER      ")
    print("==================================================")
    print(f"Target Profile Radius:      {target_strut_radius*100:.1f} cm")
    print(f"Extrusion Speed:            {extrusion_velocity*100:.1f} cm/s")
    print("--------------------------------------------------")
    print(f"Internal Jet Pressure:      {p_internal_total:.2f} Pa")
    print(f"MHD Confinement Pressure:   {p_magnetic_confinement:.2f} Pa")
    print("==================================================")
    print("VERDICT:")
    if p_magnetic_confinement > p_internal_total:
        safety_factor = p_magnetic_confinement / p_internal_total
        print(f"SUCCESS! Magnetic nozzle stabilizes the liquid jet.")
        print(f"Confinement Safety Factor: {safety_factor:.2f}")
        print("The aluminum strut is extruded perfectly without physical walls.")
    else:
        print("WARNING: Jet disintegrates! Increase magnetic field (B) to stabilize the nozzle.")

if __name__ == "__main__":
    simulate_mhd_extruder()
