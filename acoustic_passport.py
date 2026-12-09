import numpy as np

def simulate_acoustic_passport(has_defect=False):
    # Параметры симуляции сигнала
    sampling_rate = 1000  # Частота дискретизации датчиков (Гц)
    duration = 1.0        # Длительность записи (секунда)
    t = np.linspace(0, duration, int(sampling_rate * duration), endpoint=False)
    
    # Базовый гул здорового двигателя Стирлинга (120 Гц)
    f_stirling = 120.0
    signal = np.sin(2 * np.pi * f_stirling * t)
    
    # Добавляем белый шум космоса и работы электроники
    signal += np.random.normal(0, 0.2, size=t.shape)
    
    # Симулируем появление дефекта в стыковочном узле (люфт/трещина)
    if has_defect:
        # Люфт начинает генерировать паразитную гармонику (дребезг на 240 Гц)
        f_defect = 240.0
        signal += 0.5 * np.sin(2 * np.pi * f_defect * t)
    
    # Быстрое преобразование Фурье (FFT) для анализа спектра частот
    fft_values = np.abs(np.fft.rfft(signal))
    fft_freqs = np.fft.rfftfreq(len(signal), d=1/sampling_rate)
    
    # Поиск пиковых частот в спектре
    peak_indices = np.where(fft_values > 100)[0]
    detected_freqs = fft_freqs[peak_indices]
    
    print("==================================================")
    print("      PROJECT MK-1: ACOUSTIC PASSPORT ANALYSIS    ")
    print("==================================================")
    print(f"Simulating Core Status: {'[ DEFECT DETECTED ]' if has_defect else '[ HEALTHY ]'}")
    print("--------------------------------------------------")
    print("Detected dominant structural frequencies:")
    for freq in detected_freqs:
        if round(freq) > 0:
            print(f" -> {freq:.1f} Hz")
    print("--------------------------------------------------")
    
    # Вердикт автоматики МК-1
    if any(np.isclose(detected_freqs, 240.0, atol=5)):
        print("VERDICT: WARNING! 240 Hz sub-harmonic detected.")
        print("This synthetic demo detects a spectral change but does not determine its location or severity.")
    else:
        print("No simulated 240 Hz component detected; this demo does not certify frame integrity.")
    print("==================================================")

if __name__ == "__main__":
    # Проверим сначала здоровую раму
    simulate_acoustic_passport(has_defect=False)
    print("\n")
    # Проверим раму, когда узел разболтался
    simulate_acoustic_passport(has_defect=True)
