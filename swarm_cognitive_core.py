import numpy as np
import time
from typing import Dict, List, Tuple

class SwarmCognitiveNodeMK1:
    def __init__(self, node_id: int, initial_vector: np.ndarray, precision: float = 0.15):
        """
        Демонстрационный узел с простым предсказанием и пороговой коррекцией.
        
        :param node_id: Уникальный бортовой номер бота в стае.
        :param initial_vector: Числовой вектор состояния; единицы и масштабы
            компонентов здесь не заданы.
        :param precision: Коэффициент обновления состояния при превышении порога,
            а не оценка статистической точности.
        """
        self.node_id = node_id
        # Internal state used by the simple prediction/update rule.
        self.internal_world_model = np.array(initial_vector, dtype=float)
        self.precision = precision
        
        # Метрики когнитивной нагрузки на процессор
        self.saved_cpu_cycles = 0
        self.heavy_compute_cycles = 0

    def predict_next_state(self) -> np.ndarray:
        """
        Apply the example's fixed prediction rule.

        This is not a learned or validated physical model: the value at index 3
        is added to the first three components with a fixed factor.
        """
        prediction = self.internal_world_model.copy()
        prediction[0:3] += prediction[3] * 0.1  # Изменение координат (X,Y,Z) на основе скорости
        return prediction

    def process_sensory_input(self, raw_sensor_data: np.ndarray) -> Tuple[np.ndarray, bool]:
        """
        Compare the input with the simple prediction and update the state.

        The residual uses an unweighted Euclidean norm across all components
        and a fixed threshold. Mixed units, sensor noise, hierarchical
        predictive coding, and free-energy minimization are not modeled.
        The returned flag and counters do not measure actual heavy computation
        or CPU/energy savings.
        """
        # 1. Генерируем прогноз
        predicted_state = self.predict_next_state()
        
        # 2. Вычисляем ошибку предсказания (Prediction Error)
        prediction_error = raw_sensor_data - predicted_state
        
        # Unweighted residual magnitude; not a calibrated uncertainty measure.
        error_energy = np.linalg.norm(prediction_error)
        
        # 3. Compare against the example's fixed residual threshold.
        cognitive_threshold = 0.05
        
        if error_energy > cognitive_threshold:
            # Apply the example's fixed state correction.
            self.internal_world_model = predicted_state + (self.precision * prediction_error)
            self.heavy_compute_cycles += 1
            is_heavy = True
        else:
            # Accept the prediction and count this below-threshold call.
            self.internal_world_model = predicted_state
            self.saved_cpu_cycles += 1
            is_heavy = False
            
        return prediction_error, is_heavy

    def transmit_telemetry(self, prediction_error: np.ndarray) -> Dict:
        """
        Build a telemetry-shaped dictionary from the supplied residual.

        This method does not transmit data or implement swarm consensus.
        ``model_confidence`` is a heuristic transform of the residual norm,
        not a calibrated confidence or network-consensus value.
        """
        return {
            "from_node": self.node_id,
            "prediction_error_tensor": prediction_error.tolist(),
            "model_confidence": 1.0 / (1.0 + np.linalg.norm(prediction_error))
        }

# --- ИНТЕГРАЦИОННЫЙ ТЕСТ МЕГАПРОЕКТА ---
if __name__ == "__main__":
    print("🐺 МК-1: Демонстрация пороговой коррекции остатка...")
    
    # Инициализируем Буксир-1 (Координаты XYZ = 0,0,0; Скорость = 7800 м/с; Резонанс куба = 440 Гц)
    bot_1 = SwarmCognitiveNodeMK1(
        node_id=1, 
        initial_vector=[0.0, 0.0, 0.0, 7800.0, 440.0]
    )
    
    # Симулируем 5 тактов стабильного полета (орбита совпадает с внутренней моделью)
    stable_orbit_data = [
        np.array([0.0, 0.0, 0.0, 7800.0, 440.0]),
        np.array([78.0, 0.0, 0.0, 7800.0, 440.0]),
        np.array([156.0, 0.0, 0.0, 7800.0, 440.0]),
        np.array([234.0, 0.0, 0.0, 7800.0, 440.0]),
        np.array([312.0, 0.0, 0.0, 7800.0, 440.0])
    ]
    
    # На 6-м такте происходит аномалия: "Эффект Буль" при стыковке гасит импульс, скорость падает, рама вибрирует
    anomaly_data = np.array([390.0, 5.0, -2.0, 7500.0, 448.5])
    
    all_telemetry = stable_orbit_data + [anomaly_data]
    
    for tick, sensor_readout in enumerate(all_telemetry):
        error, cpu_stressed = bot_1.process_sensory_input(sensor_readout)
        packet = bot_1.transmit_telemetry(error)
        
        status = "Порог превышен" if cpu_stressed else "Ниже порога"
        print(f"Такт {tick+1} | {status} | Норма остатка: {np.linalg.norm(error):.4f} | Эвристическое значение: {packet['model_confidence']:.2f}")

    print("="*65)
    total_ticks = bot_1.saved_cpu_cycles + bot_1.heavy_compute_cycles
    efficiency = (bot_1.saved_cpu_cycles / total_ticks) * 100
    print(f"📊 Доля подпороговых тактов в этой демонстрации: {efficiency:.1f}%")
