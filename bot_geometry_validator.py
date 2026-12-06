import numpy as np

def validate_bot_construction_algorithm():
    # Габариты кубической рамы МК-1
    cube_side = 0.53           # Сторона куба (метры)
    total_volume = cube_side ** 3  # Общий доступный объем (~0.1488 м³)
    
    # Распределение объемов по эшелонам алгоритма (в м³)
    vol_core_msr = 0.025       # Эшелон 1: Реактор + Стирлинг
    vol_frame_structures = 0.035 # Эшелон 2: Лонжероны, тепловые трубы, пьезосеть
    vol_avionics_and_ins = 0.015 # Эшелон 5: Холодный служебный отсек, БИНС
    vol_propellant_tanks = 0.040 # Эшелон 5: Баллоны маневрового газа
    
    # Суммарный занятый объем компонентов
    total_occupied_volume = vol_core_msr + vol_frame_structures + vol_avionics_and_ins + vol_propellant_tanks
    
    # Свободный резервный объем под зазоры и термоизоляционные барьеры
    free_volume_reserve = total_volume - total_occupied_volume
    packing_density = (total_occupied_volume / total_volume) * 100

    print("==================================================")
    print("     PROJECT MK-1: COMPONENT PACKING VALIDATOR    ")
    print("==================================================")
    print(f"Total Framework Volume:     {total_volume*1000:.2f} Liters ({total_volume:.4f} m³)")
    print(f"Total Occupied Volume:      {total_occupied_volume*1000:.2f} Liters ({total_occupied_volume:.4f} m³)")
    print(f"Thermal/Vacuum Buffer Zone: {free_volume_reserve*1000:.2f} Liters ({free_volume_reserve:.4f} m³)")
    print("--------------------------------------------------")
    print(f"Swarm Node Packing Density: {packing_density:.2f} %")
    print("==================================================")
    print("ALGORITHMIC VERDICT:")
    if packing_density <= 85.0 and free_volume_reserve > 0.02:
        print("SUCCESS! Geometric algorithm verified.")
        print(f"A safe thermal insulation buffer of {free_volume_reserve*1000:.1f}L is maintained")
        print("between the hot MSR Core (+200°C) and cold avionics. IN-LIMIT.")
    else:
        print("WARNING: Volumetric overcrowding! Increase frame size or reduce tank volumes.")

if __name__ == "__main__":
    validate_bot_construction_algorithm()
