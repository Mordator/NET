import numpy as np

def calculate_piezo_harvesting():
    # Параметры генератора энергии (Harvesting с частоты 120 Гц Стирлинга)
    vibration_freq_hz = 120.0
    harvested_power_per_cycle_uw = 45.0  # Выработка пьезо-балки за одно колебание (микроватт)
    
    # Мощность, собираемая генератором в секунду (Ватты)
    total_harvested_power_w = (vibration_freq_hz * harvested_power_per_cycle_uw) / 1e6
    
    # Потребление датчика при фиксации трещины (микро-событие длится 0.005 секунды)
    adc_sampling_power_w = 0.002        # Потребление чипа АЦП в активном режиме (2 мВт)
    laser_pulse_power_w = 0.015         # Потребление ИК-пиколазера при вспышке (15 мВт)
    event_duration_sec = 0.005          # Длительность оцифровки и передачи SOS
    
    # Энергия, необходимая на одну передачу сигнала (Джоули)
    energy_per_event_j = (adc_sampling_power_w + laser_pulse_power_w) * event_duration_sec
    
    # Энергия, которую генератор накапливает в ионисторе за 1 секунду работы Стирлинга
    energy_stored_per_sec_j = total_harvested_power_w * 1.0

    print("==================================================")
    print("    PROJECT MK-1: PIEZO HARVESTING & OPTIC CONV   ")
    print("==================================================")
    print(f"Stirling Vibration Input:     {vibration_freq_hz:.1f} Hz")
    print(f"Harvested Power from Noise:   {total_harvested_power_w * 1000:.2f} mWatts")
    print("--------------------------------------------------")
    print(f"Energy Stored per Second:     {energy_stored_per_sec_j * 1e6:.2f} uJoules")
    print(f"Energy Needed per SOS Flash:  {energy_per_event_j * 1e6:.2f} uJoules")
    print("==================================================")
    print("ENERGY BALANCE VERDICT:")
    if energy_stored_per_sec_j > energy_per_event_j:
        refuel_ratio = energy_stored_per_sec_j / energy_per_event_j
        print(f"SUCCESS! Sensor is 100% autonomous. Energy margin: {refuel_ratio:.2f}x")
        print("The node can fire optical telemetry using zero battery grid power.")
    else:
        print("WARNING: Deficit! Not enough vibration energy. Increase piezo-crystal volume.")

if __name__ == "__main__":
    calculate_piezo_harvesting()
