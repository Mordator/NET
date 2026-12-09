import numpy as np

def simulate_lidar_system(distance_meters, is_neighbor_in_sight=False, radio_failure=False):
    # Базовые параметры лазерного лидара МК-1
    max_power_watts = 15.0       # Максимальная мощность в режиме дальнего поиска (15 Вт)
    safe_matrix_threshold = 0.01 # Безопасный порог засветки для оптики соседа (Вт)
    
    print("==================================================")
    print("     PROJECT MK-1: ADAPTIVE LIDAR & SOS COMMS     ")
    print("==================================================")
    print(f"Current Distance to Target: {distance_meters:.1f} meters")
    
    # 1. Адаптивное управление мощностью (Закон обратных квадратов)
    # Сила излучения падает с расстоянием, поэтому вблизи мощность нужно гасить
    if distance_meters < 20.0:
        # Снижаем мощность пропорционально близости
        current_power = max_power_watts * ((distance_meters / 100.0) ** 2)
        if current_power < 0.001:
            current_power = 0.001 # Физический минимум излучателя
    else:
        current_power = max_power_watts
        
    print(f"Lidar Transmitter Power:   {current_power:.4f} Watts")
    
    # 2. Проверка безопасности соседа
    if is_neighbor_in_sight and distance_meters < 15.0:
        if current_power <= safe_matrix_threshold:
            print(" -> STATUS: [ SAFE ] Laser power is below blinding threshold.")
            print(" -> ACTION: Active sector masking enabled using node geometry from the exchange protocol.")
        else:
            print(" -> STATUS: [ CRITICAL ] Power too high! Emergency emitter throttling applied.")
            current_power = safe_matrix_threshold
            
    # 3. Резервный оптический канал связи (Если сдохло радио)
    if radio_failure and is_neighbor_in_sight:
        print("--------------------------------------------------")
        print("⚠️ EMERGENCY: Main Radio Failure Detected!")
        print("🚀 ACTION: Switching Lidar to Optical Li-Fi / SOS Mode.")
        
        # Модуляция лазера под plain-text SOS пакет
        sos_packet = "[SOS][MSR_ACTIVE][FRAME_INTEGRITY_100]"
        encoded_pulses = len(sos_packet) * 8 # 8 бит на символ
        
        print(f" -> Transmitting telemetry: {sos_packet}")
        print(f" -> Emitter Modulation:    {encoded_freq_hz := 250} kHz Link Established.")
    print("==================================================")

if __name__ == "__main__":
    # Сценарий 1: Дальний поиск мусора (Полная мощность)
    simulate_lidar_system(distance_meters=150.0, is_neighbor_in_sight=False)
    print("\n")
    # Сценарий 2: Близкая работа в рою (Мощность задушена для безопасности соседа)
    simulate_lidar_system(distance_meters=5.0, is_neighbor_in_sight=True)
    print("\n")
    # Сценарий 3: Авария радиосвязи в упор (Переход в режим лазерного SOS-модема)
    simulate_lidar_system(distance_meters=12.0, is_neighbor_in_sight=True, radio_failure=True)
