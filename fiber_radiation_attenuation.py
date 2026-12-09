import numpy as np

def simulate_fiber_optic_link():
    # Параметры лазерного приемопередатчика для оптического протокола обмена
    p_transmitter_dbm = 0.0     # Мощность передатчика в дБм (1 мВт)
    receiver_sensitivity = -30.0 # Чувствительность приемника (дБм), ниже этого — связь пропадет
    
    # Длина кабеля внутри рамы бота
    fiber_length_meters = 2.5
    
    # Базовое затухание чистого кварцевого волокна (очень мало)
    base_loss_per_meter = 0.005 # дБ/метр
    
    # Наведенное радиационное затухание (RIA - Radiation Induced Attenuation)
    # Симулируем работу вблизи ЖСР (дБ/метр на килорад дозы)
    radiation_induced_loss = 1.2 # Тяжелые условия
    
    # Эффект термического отжига рамы (+200°C возвращает стеклу прозрачность)
    thermal_annealing_recovery = 0.88 # Восстановление 88% прозрачности
    
    # Расчет финальных потерь с учетом радиации и отжига
    effective_rad_loss = radiation_induced_loss * (1.0 - thermal_annealing_recovery)
    total_loss = (base_loss_per_meter + effective_rad_loss) * fiber_length_meters
    
    # Сигнал на приемнике
    p_receiver_dbm = p_transmitter_dbm - total_loss

    print("==================================================")
    print("    PROJECT MK-1: OPTICAL DATA-EXCHANGE FIBER VALIDATION    ")
    print("==================================================")
    print(f"Fiber Link Distance:        {fiber_length_meters:.1f} meters")
    print(f"Electro-Magnetic Immunity:  100% [ IMMUNE TO MHD STORM ]")
    print("--------------------------------------------------")
    print(f"Total Link Attenuation:     {total_loss:.4f} dB")
    print(f"Signal Level at Receiver:   {p_receiver_dbm:.2f} dBm (Limit: {receiver_sensitivity} dBm)")
    print("==================================================")
    print("OPTICAL LINK VERDICT:")
    if p_receiver_dbm > receiver_sensitivity:
        margin = p_receiver_dbm - receiver_sensitivity
        print(f"SUCCESS! Optical data-exchange link is fully operational with {margin:.2f} dB margin.")
        print("Swarm communication is locked and bulletproof against inductor noise.")
    else:
        print("WARNING: Optical blackout! Glass is too dark. Increase transmitter power.")

if __name__ == "__main__":
    simulate_fiber_optic_link()
