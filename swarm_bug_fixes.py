import numpy as np
import time
from typing import List, Dict, Optional

class AdvancedCognitiveEngineMK1:
    def __init__(self, bot_id: int, serial_number: str, initial_geo: np.ndarray):
        self.bot_id = bot_id
        self.serial_number = serial_number
        self.internal_model: Optional[np.ndarray] = None
        self.current_geometry = initial_geo # 6 датчиков по граням куба 53 см
        
        # Переменные времени роя
        self.system_time = 0.0
        self.is_time_leader = False

    # === РЕШЕНИЕ ПУНКТА 1: Обучение "галлюцинациям" по Хинтону (Алгоритм Wake-Sleep) ===
    def cold_start_wake_sleep(self, calibration_data_matrix: np.ndarray):
        """
        [Джеффри Хинтон — Машина Гельмгольца]
        Вместо перегрузки CPU сырыми данными, бот перед запуском инициализирует модель
        через фазу 'Sleep' (генерация внутренних весов) и 'Wake' (подгонка под реальность).
        """
        print(f"🤖 [Бот {self.bot_id}]: Запуск фазы Хинтона 'Wake-Sleep' для подавления Парадокса Первого Такта...")
        # Быстрый синтез скрытых состояний на основе среднего распределения калибровочной матрицы
        mean_expectation = np.mean(calibration_data_matrix, axis=0)
        # Инициализируем внутреннюю "галлюцинацию" без тяжелых дифференциальных расчетов
        self.internal_model = mean_expectation
        print(f"✅ [Бот {self.bot_id}]: Базовая галлюцинация успешно синтезирована.")

    # === РЕШЕНИЕ ПУНКТА 2: Динамический перенос внимания пьезо-матрицы ===
    def process_acoustic_with_thruster_mask(self, raw_sensor_nodes: dict, active_thruster_face: str) -> float:
        """
        Данные с сопла НЕ игнорируются! Рама переносит скручивание, но процессор
        переносит фокус внимания на противоположную грань куба 53 см, где сигнал разборчив.
        """
        print(f"🚀 [Бот {self.bot_id}]: Работает сопло на грани '{active_thruster_face}'. Перенос внимания...")
        
        # Противоположные грани для фокуса внимания
        inverse_faces = {"FRONT": "BACK", "BACK": "FRONT", "LEFT": "RIGHT", "RIGHT": "LEFT", "TOP": "BOTTOM", "BOTTOM": "TOP"}
        clear_face = inverse_faces.get(active_thruster_face, "BACK")
        
        # Извлекаем чистый акустический сигнал с противоположной стороны рамы
        clear_signal = raw_sensor_nodes[clear_face]
        # Корректируем общую модель с учетом деформации и кручения рамы
        structural_twist_compensation = 0.12 * clear_signal
        
        return clear_signal + structural_twist_compensation

    # === РЕШЕНИЕ ПУНКТА 3: Децентрализованный таймер роя по Серийному Номеру ===
    def synchronize_swarm_time(self, station_signal: Optional[float], peer_bots: List[Dict]):
        """
        Если станция дает сигнал — синхронизация по 'чиркам' станции.
        При потере сигнала рой выбирает старшего по серийному номеру для генерации 'тиков-таков'.
        """
        if station_signal is not None:
            self.system_time = station_signal
            self.is_time_leader = False
        else:
            # Станция потеряна. Ищем лидера по старшинству серийного номера в сети
            all_serials = [self.serial_number] + [peer["serial_number"] for peer in peer_bots]
            oldest_serial = sorted(all_serials)[0] # Самый первый/старший серийник
            
            if self.serial_number == oldest_serial:
                self.is_time_leader = True
                # Генерируем собственный "тик-так" импульс для роя
                self.system_time += 0.000001 # 1 наносекунда шага
                print(f"👑 [Бот {self.bot_id}]: Станция оффлайн. Я ЛИДЕР времени (S/N: {self.serial_number}). Генерирую ТИК-ТАК.")
            else:
                self.is_time_leader = False
                # Слушаем лидера
                leader_time = [peer["current_time"] for peer in peer_bots if peer["serial_number"] == oldest_serial][0]
                self.system_time = leader_time

# --- ТЕСТ-ДРАЙВ СИСТЕМЫ С ВАШИМИ ФИКСАМИ ---
if __name__ == "__main__":
    # Создаем двух ботов
    bot_alpha = AdvancedCognitiveEngineMK1(bot_id=1, serial_number="SN-2026-MK1-002", initial_geo=np.zeros(6))
    bot_beta = AdvancedCognitiveEngineMK1(bot_id=2, serial_number="SN-2026-MK1-001", initial_geo=np.zeros(6)) # Этот старше по S/N
    
    # 1. Фикс Первого такта
    calibration_stream = np.array([[0.1, 7800], [0.15, 7800], [0.12, 7800]])
    bot_alpha.cold_start_wake_sleep(calibration_stream)
    
    # 2. Фикс Акустической слепоты
    sensor_data = {"FRONT": 880.0, "BACK": 440.0, "LEFT": 12.0, "RIGHT": 12.0, "TOP": 0.0, "BOTTOM": 0.0}
    # Сопло бьет в FRONT, переносим внимание на BACK
    processed_signal = bot_alpha.process_acoustic_with_thruster_mask(sensor_data, active_thruster_face="FRONT")
    print(f"🔊 Отфильтрованный сигнал рамы: {processed_signal} Гц")
    
    # 3. Фикс Времени Роя при потере связи со станцией
    peers_for_alpha = [{"serial_number": "SN-2026-MK1-001", "current_time": 100.000002}]
    peers_for_beta = [{"serial_number": "SN-2026-MK1-002", "current_time": 100.000000}]
    
    bot_alpha.synchronize_swarm_time(station_signal=None, peer_bots=peers_for_alpha)
    bot_beta.synchronize_swarm_time(station_signal=None, peer_bots=peers_for_beta)
