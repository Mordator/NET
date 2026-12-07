import numpy as np

class ThermalShockAbsorberMK1:
    def __init__(self, max_die_temp: float = 85.0, radiator_efficiency: float = 0.4):
        """
        Тепловой демпфер когнитивного ядра МК-1.
        
        :param max_die_temp: Максимальная температура кристалла процессора (°C).
        :param radiator_efficiency: Коэффициент рассеивания тепла рамы 53 см.
        """
        self.cpu_temperature = 35.0  # Номинальная температура в режиме сна (IDLE)
        self.max_die_temp = max_die_temp
        self.radiator_efficiency = radiator_efficiency
        self.bypass_valve_open = False  # Клапан сброса тепла в контур реактора MSR

    def dynamic_thermal_control(self, prediction_error_energy: float, cpu_load_requested: float) -> dict:
        """
        Упреждающий тепловой контроль: связь когнитивной нагрузки и физики Стефана-Больцмана.
        """
        # Закон Стефана-Больцмана (упрощенный ИК-сброс рамы 53 см):
        # Теплоотдача растет пропорционально 4-й степени температуры, но в вакууме инерция огромна
        radiated_heat = self.radiator_efficiency * ((self.cpu_temperature / 100) ** 4)
        
        # Вычисляем тепловыделение процессора от запрашиваемой когнитивной задачи
        generated_heat = cpu_load_requested * 0.45 
        
        # РЕШЕНИЕ: Упреждающий триггер. Если ошибка предсказания только начинает расти, 
        # мы ЗАРАНЕЕ открываем обходной клапан охлаждения до того, как кристалл раскалится.
        if prediction_error_energy > 0.5 and not self.bypass_valve_open:
            self.bypass_valve_open = True
            action = "⚠️ PREEMPTIVE COOLING ACTIVATED: Opening MSR bypass thermal loop!"
        elif prediction_error_energy <= 0.5 and self.bypass_valve_open:
            self.bypass_valve_open = False
            action = "✅ THERMAL STABILIZED: Closing bypass loop."
        else:
            action = "NOMINAL MONITORING"

        # Считаем итоговое изменение температуры кристалла за такт
        cooling_factor = 2.5 if self.bypass_valve_open else 0.5
        self.cpu_temperature += generated_heat - (radiated_heat + cooling_factor)
        
        # Аварийный троттлинг (если физика не справляется)
        if self.cpu_temperature >= self.max_die_temp:
            self.cpu_temperature = self.max_die_temp
            status = "CRITICAL: CPU Throttling Engaged!"
        else:
            status = "SAFE OPERATION"

        return {
            "action": action,
            "status": status,
            "cpu_temp_celsius": round(self.cpu_temperature, 2),
            "msr_bypass_status": "OPEN" if self.bypass_valve_open else "CLOSED"
        }

# --- Тестирование теплового удара при аномалии ---
if __name__ == "__main__":
    thermal_core = ThermalShockAbsorberMK1()
    
    # Симулируем резкий скачок: бот спал, а потом бац — Эффект Буль, нужно считать стыковку мусора
    mission_timeline = [
        {"error": 0.01, "load": 5.0},   # Спим
        {"error": 0.02, "load": 5.0},   # Спим
        {"error": 2.85, "load": 100.0}, # РЕЗКИЙ СКАЧОК (Аномалия!)
        {"error": 1.50, "load": 80.0},  # Вычисления продолжаются
        {"error": 0.10, "load": 10.0}   # Ошибка подавлена, уходим в сон
    ]
    
    print("❄️ ИСПЫТАНИЕ ТЕПЛОВОГО ПРЕДОХРАНИТЕЛЯ КОРПУСА МК-1\n" + "="*60)
    for tick, state in enumerate(mission_timeline):
        report = thermal_core.dynamic_thermal_control(state["error"], state["load"])
        print(f"Такт {tick+1} | Нагрузка CPU: {state['load']}% | Темп: {report['cpu_temp_celsius']}°C | Контур: {report['msr_bypass_status']}")
        print(f"       -> Логика: {report['action']} [{report['status']}]")
