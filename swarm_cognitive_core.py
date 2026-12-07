import numpy as np
import time
from typing import Dict, List, Tuple

class SwarmCognitiveNodeMK1:
    def __init__(self, node_id: int, initial_vector: np.ndarray, precision: float = 0.15):
        """
        Узел коллективного сознания МК-1 по принципам Гельмгольца-Рао-Сета.
        
        :param node_id: Уникальный бортовой номер бота в стае.
        :param initial_vector: Вектор состояния [X, Y, Z, Скорость, Акустический_Резонанс]
        :param precision: Прецизионность (чувствительность к ошибкам предсказания).
        """
        self.node_id = node_id
        # "Контролируемая галлюцинация" — внутренняя модель реальности текущего бота
        self.internal_world_model = np.array(initial_vector, dtype=float)
        self.precision = precision
        
        # Метрики когнитивной нагрузки на процессор
        self.saved_cpu_cycles = 0
        self.heavy_compute_cycles = 0

    def predict_next_state(self) -> np.ndarray:
        """
        [Герман фон Гельмгольц — Бессознательное умозаключение]
        Экстраполяция состояния системы на основе внутренних законов физики.
        Процессор генерирует ожидание до получения сырых данных.
        """
        # Упрощенная физика: объект по инерции смещается вперед, частота Стирлинга стабильна
        prediction = self.internal_world_model.copy()
        prediction[0:3] += prediction[3] * 0.1  # Изменение координат (X,Y,Z) на основе скорости
        return prediction

    def process_sensory_input(self, raw_sensor_data: np.ndarray) -> Tuple[np.ndarray, bool]:
        """
        [Раджеш Рао — Минимизация ошибки предсказания]
        Сравнение "галлюцинации" с жесткой космической реальностью.
        """
        # 1. Генерируем прогноз
        predicted_state = self.predict_next_state()
        
        # 2. Вычисляем ошибку предсказания (Prediction Error)
        prediction_error = raw_sensor_data - predicted_state
        
        # Интегральное значение ошибки (метрика хаоса / удивления системы)
        error_energy = np.linalg.norm(prediction_error)
        
        # 3. Порог активации процессора (если ошибка внутри шума — процессор "спит")
        cognitive_threshold = 0.05
        
        if error_energy > cognitive_threshold:
            # [Анил Сет — Коррекция галлюцинации]
            # Ошибка велика (например, удар, маневр или микротрещина), обновляем модель
            self.internal_world_model = predicted_state + (self.precision * prediction_error)
            self.heavy_compute_cycles += 1
            is_heavy = True
        else:
            # Ошибка ничтожна. Утверждаем прогноз как истину. Процессор разгружен!
            self.internal_world_model = predicted_state
            self.saved_cpu_cycles += 1
            is_heavy = False
            
        return prediction_error, is_heavy

    def transmit_telemetry(self, prediction_error: np.ndarray) -> Dict:
        """
        [Дано Балог — Роевой интерфейс]
        Вместо отправки тяжелых гигабайт сырых логов, бот транслирует в стаю
        ТОЛЬКО свою ошибку предсказания. Это разгружает каналы связи лазерной связи.
        """
        return {
            "from_node": self.node_id,
            "prediction_error_tensor": prediction_error.tolist(),
            "model_confidence": 1.0 / (1.0 + np.linalg.norm(prediction_error))
        }

# --- ИНТЕГРАЦИОННЫЙ ТЕСТ МЕГАПРОЕКТА ---
if __name__ == "__main__":
    print("🐺 МЕГАПРОЕКТ МК-1: Запуск предсказательного когнитивного ядра роя...")
    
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
        
        status = "🔥 ТЯЖЕЛЫЙ РАСЧЕТ" if cpu_stressed else "💤 ПРОЦЕССОР СПИТ"
        print(f"Такт {tick+1} | {status} | Ошибка роя: {np.linalg.norm(error):.4f} | Доверие сети: {packet['model_confidence']:.2f}")

    print("="*65)
    total_ticks = bot_1.saved_cpu_cycles + bot_1.heavy_compute_cycles
    efficiency = (bot_1.saved_cpu_cycles / total_ticks) * 100
    print(f"📊 ЭКОНОМИЯ ЭНЕРГИИ КУБА 53 СМ: Процессор отдыхал {efficiency:.1f}% полетного времени!")
