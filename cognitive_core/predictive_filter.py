import numpy as np
from typing import Tuple

class HelmholtzRaoFilter:
    """
    Пороговый фильтр остатка, вдохновленный идеей сравнения предсказания с входом.

    Прогнозом служит копия текущего состояния; остаток сравнивается с порогом
    по невзвешенной евклидовой норме. При превышении состояния обновляется
    на долю остатка. Иерархическое предсказательное кодирование, минимизация
    свободной энергии и измерение экономии CPU/энергии не реализованы.
    Счетчик cpu_saved_cycles отражает только число подпороговых вызовов.
    """
    def __init__(self, state_dim: int, threshold: float = 0.05, learning_rate: float = 0.2):
        self.state = np.zeros(state_dim, dtype=float)
        self.threshold = threshold
        self.alpha = learning_rate
        self.cpu_saved_cycles = 0

    def compute_differential_error(self, raw_telemetry: np.ndarray) -> Tuple[np.ndarray, bool]:
        # Генерация предсказания реальности
        predicted_state = self.state.copy() 
        
        # Вычисление тензора ошибки
        prediction_error = raw_telemetry - predicted_state
        error_norm = np.linalg.norm(prediction_error)
        
        # Проверка порога активации тяжелых вычислений
        if error_norm > self.threshold:
            self.state += self.alpha * prediction_error
            heavy_compute_triggered = True
        else:
            self.cpu_saved_cycles += 1
            heavy_compute_triggered = False
            
        return prediction_error, heavy_compute_triggered
