import numpy as np
import time
from typing import List, Dict, Optional

class AdvancedCognitiveEngineMK1:
    """Example routines for calibration, sensor selection, and peer time copying.

    These routines are heuristics, not Wake-Sleep learning, validated acoustic
    compensation, or a decentralized consensus protocol.
    """

    def __init__(self, bot_id: int, serial_number: str, initial_geo: np.ndarray):
        self.bot_id = bot_id
        self.serial_number = serial_number
        self.internal_model: Optional[np.ndarray] = None
        self.current_geometry = initial_geo # 6 датчиков по граням куба 53 см
        
        # Переменные времени роя
        self.system_time = 0.0
        self.is_time_leader = False

    # Mean initialization only; not Hinton's Wake-Sleep algorithm.
    def cold_start_wake_sleep(self, calibration_data_matrix: np.ndarray):
        """
        Initialize the model to the component-wise calibration-data mean.

        The method name is retained for compatibility; no Wake-Sleep phases,
        generative model, or learning procedure are performed.
        """
        print(f"🤖 [Бот {self.bot_id}]: Инициализация модели средним калибровочных данных...")
        mean_expectation = np.mean(calibration_data_matrix, axis=0)
        self.internal_model = mean_expectation
        print(f"✅ [Бот {self.bot_id}]: Среднее калибровочных данных установлено как начальная модель.")

    # Heuristic sensor selection and scaling.
    def process_acoustic_with_thruster_mask(self, raw_sensor_nodes: dict, active_thruster_face: str) -> float:
        """
        Select the opposite-face value and apply a fixed 12% scaling heuristic.

        This routine does not estimate structural deformation or validate that
        the selected signal is clearer.
        """
        print(f"🚀 [Бот {self.bot_id}]: Сопло на грани '{active_thruster_face}'; выбор противоположного датчика...")
        
        # Противоположные грани для фокуса внимания
        inverse_faces = {"FRONT": "BACK", "BACK": "FRONT", "LEFT": "RIGHT", "RIGHT": "LEFT", "TOP": "BOTTOM", "BOTTOM": "TOP"}
        clear_face = inverse_faces.get(active_thruster_face, "BACK")
        
        # Read the value on the selected opposite face.
        clear_signal = raw_sensor_nodes[clear_face]
        # Fixed heuristic scaling; not a physical compensation model.
        structural_twist_compensation = 0.12 * clear_signal
        
        return clear_signal + structural_twist_compensation

    # Peer-time selection heuristic.
    def synchronize_swarm_time(self, station_signal: Optional[float], peer_bots: List[Dict]):
        """
        Copy station time, or select a peer by lexicographic serial number.

        This uses only the supplied peer list and does not implement a
        decentralized election, consensus, or fault-tolerant clock protocol.
        """
        if station_signal is not None:
            self.system_time = station_signal
            self.is_time_leader = False
        else:
            # Select the lexicographically smallest serial in this local view.
            all_serials = [self.serial_number] + [peer["serial_number"] for peer in peer_bots]
            oldest_serial = sorted(all_serials)[0]
            
            if self.serial_number == oldest_serial:
                self.is_time_leader = True
                self.system_time += 0.000001
                print(f"Бот {self.bot_id}: станция недоступна; локально выбранный serial: {self.serial_number}.")
            else:
                self.is_time_leader = False
                leader_time = [peer["current_time"] for peer in peer_bots if peer["serial_number"] == oldest_serial][0]
                self.system_time = leader_time

# --- Demonstration of the example routines ---
if __name__ == "__main__":
    # Создаем двух ботов
    bot_alpha = AdvancedCognitiveEngineMK1(bot_id=1, serial_number="SN-2026-MK1-002", initial_geo=np.zeros(6))
    bot_beta = AdvancedCognitiveEngineMK1(bot_id=2, serial_number="SN-2026-MK1-001", initial_geo=np.zeros(6)) # Этот старше по S/N
    
    # 1. Demonstrate mean initialization.
    calibration_stream = np.array([[0.1, 7800], [0.15, 7800], [0.12, 7800]])
    bot_alpha.cold_start_wake_sleep(calibration_stream)
    
    # 2. Demonstrate opposite-face selection and fixed scaling.
    sensor_data = {"FRONT": 880.0, "BACK": 440.0, "LEFT": 12.0, "RIGHT": 12.0, "TOP": 0.0, "BOTTOM": 0.0}
    # The routine selects BACK when FRONT is specified.
    processed_signal = bot_alpha.process_acoustic_with_thruster_mask(sensor_data, active_thruster_face="FRONT")
    print(f"🔊 Результат эвристики выбора и масштабирования: {processed_signal}")
    
    # 3. Demonstrate local peer-time selection without station input.
    peers_for_alpha = [{"serial_number": "SN-2026-MK1-001", "current_time": 100.000002}]
    peers_for_beta = [{"serial_number": "SN-2026-MK1-002", "current_time": 100.000000}]
    
    bot_alpha.synchronize_swarm_time(station_signal=None, peer_bots=peers_for_alpha)
    bot_beta.synchronize_swarm_time(station_signal=None, peer_bots=peers_for_beta)
