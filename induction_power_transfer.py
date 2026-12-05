import numpy as np

def calculate_induction_transfer():
    # Параметры передатчика (Бот МК-1)
    p_stirling_electric = 1000.0   # 1 кВт электрической мощности с одного бота
    frequency = 150000.0           # Частота ВЧ-импульса (150 кГц)
    
    # Параметры вакуумного интерфейса (Сухая бесконтактная стыковка)
    air_gap_meters = 0.05          # Зазор между излучателем бота и катушкой рамы (5 см)
    coupling_coefficient = 0.82    # Коэффициент магнитной связи для соосных катушек в вакууме
    
    # Расчет потерь в индукционном зазоре
    # Передаваемая мощность падает пропорционально квадрату расстояния и коэффициенту связи
    received_power = p_stirling_electric * (coupling_coefficient ** 2)
    power_lost_as_heat = p_stirling_electric - received_power
    
    # Проверка теплоотвода приемной катушки рамы (площадь ~0.05 м2)
    # Потери выделяются в виде тепла на меди/алюминии катушки, рама должна их излучить
    area_coil = 0.05
    sigma = 5.670374e-8
    emissivity = 0.85
    
    # Температура катушки при радиационном охлаждении: T = (Q / (eps * sigma * A))^(1/4)
    t_coil_k = (power_lost_as_heat / (emissivity * sigma * area_coil)) ** 0.25
    t_coil_c = t_coil_k - 273.15

    print("==================================================")
    print("   PROJECT MK-1: WIRELESS INDUCTION INTERFACE    ")
    print("==================================================")
    print(f"Input Power per Node:        {p_stirling_electric/1000:.1f} kW")
    print(f"Inductive Gap:               {air_gap_meters*100:.1f} cm (Dry Interface)")
    print(f"Magnetic Coupling Coeff (k): {coupling_coefficient:.2f}")
    print("--------------------------------------------------")
    print(f"Received Power on Electrode: {received_power:.2f} W")
    print(f"Parasitic Heat Loss:         {power_lost_as_heat:.2f} W")
    print(f"Coil Equilibrium Temp:       {t_coil_c:.1f} °C")
    print("==================================================")
    print("VERDICT:")
    if t_coil_c < 300.0:
        print("SUCCESS! Dry induction interface is stable.")
        print("Waste heat on coils is fully dissipated by the frame radiation.")
    else:
        print("WARNING: Overheating. Reduce air gap or increase coil cooling area.")

if __name__ == "__main__":
    calculate_induction_transfer()
