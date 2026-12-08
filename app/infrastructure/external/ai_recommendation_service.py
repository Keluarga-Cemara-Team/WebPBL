from typing import Any, Dict, List, Optional, Tuple


class WellnessRecommendationService:
    """
    Generator Rekomendasi Personal Dinamis (Rule-Based) tanpa API eksternal.
    Menyusun paragraf rekomendasi berbahasa Indonesia yang personal dan aplikatif
    berdasarkan hasil prediksi ML (burnout_risk, burnout_score) serta faktor pemicu
    aktual dari jawaban survei responden.
    """

    @staticmethod
    def _to_float(val: Any) -> Optional[float]:
        if val is None or val == "":
            return None
        try:
            return float(val)
        except (ValueError, TypeError):
            return None

    def generate(
        self,
        features: Dict[str, Any],
        burnout_risk: str,
        burnout_score: float,
        category_label: str,
    ) -> Tuple[str, str]:
        """
        Menghasilkan (teks_rekomendasi_personal, sumber).
        sumber selalu bernilai 'rule_based_dynamic'.
        """
        risk_norm = str(burnout_risk or "Moderate").strip().lower()
        sleep_hours = self._to_float(features.get("sleep_hours"))
        screen_hours = self._to_float(features.get("screen_time_hours"))
        coffee_cups = self._to_float(features.get("coffee_cups_per_day"))
        meditation_min = self._to_float(features.get("meditation_minutes"))
        mood_score = self._to_float(features.get("mood_score"))
        work_hours = self._to_float(features.get("work_hours_per_week"))
        stress = str(features.get("stress_level") or "").strip().lower()
        sleep_quality = str(features.get("sleep_quality") or "").strip().lower()

        # 1. Kalimat pembuka sesuai tingkat risiko ML
        if risk_norm == "high":
            opening = f"Tingkat risiko burnout Anda terdeteksi tinggi (skor {burnout_score:.1f}/100)."
        elif risk_norm == "low":
            opening = f"Kondisi Anda saat ini berada pada risiko burnout rendah (skor {burnout_score:.1f}/100)."
        else:
            opening = f"Terdeteksi risiko burnout tingkat sedang (skor {burnout_score:.1f}/100)."

        # 2. Identifikasi pemicu spesifik & saran aksi berdasarkan angka aktual pengguna
        triggers: List[str] = []
        actions: List[str] = []

        if sleep_hours is not None and sleep_hours < 6.5:
            triggers.append(f"durasi tidur {sleep_hours:g} jam")
            actions.append("prioritaskan tidur minimal 7 jam malam ini")
        elif sleep_quality in ("poor", "buruk"):
            triggers.append("kualitas tidur yang kurang optimal")
            actions.append("hindari layar 30 menit sebelum tidur agar kualitas istirahat membaik")

        if screen_hours is not None and screen_hours >= 8.0:
            triggers.append(f"waktu layar {screen_hours:g} jam")
            actions.append("terapkan jeda layar 20-20-20 setiap jam")

        if stress in ("high", "berat") or (work_hours is not None and work_hours >= 50):
            triggers.append("beban aktivitas dan stres yang tinggi")
            actions.append("pecah tugas besar menjadi target kecil dan jadwalkan istirahat teratur")

        if coffee_cups is not None and coffee_cups >= 4:
            triggers.append(f"konsumsi kopi {int(coffee_cups)} cangkir")
            actions.append("batasi kafein setelah pukul 14.00 dan perbanyak air putih")

        if mood_score is not None and mood_score < 45:
            triggers.append(f"suasana hati yang menurun ({int(mood_score)}/100)")
            actions.append("luangkan waktu berbicara dengan orang terdekat atau melakukan aktivitas yang menenangkan")

        if meditation_min is not None and meditation_min < 10 and risk_norm != "low":
            actions.append("coba sesi pernapasan dalam atau meditasi ringan 5-10 menit")

        # 3. Rangkai menjadi 2-3 kalimat natural
        if triggers:
            top_triggers = " dan ".join(triggers[:2])
            middle = f"Pemicu utama yang perlu diperhatikan adalah {top_triggers}."
        elif risk_norm == "low":
            middle = "Pola istirahat dan keseimbangan aktivitas harian Anda sudah berjalan cukup baik."
        else:
            middle = "Ritme aktivitas harian Anda mulai menunjukkan tanda kelelahan yang perlu dijaga."

        if actions:
            top_actions = ", serta ".join(actions[:2])
            closing = f"Disarankan untuk {top_actions}."
        elif risk_norm == "low":
            closing = "Pertahankan kebiasaan positif ini, tetap jaga waktu tidur, dan sisipkan jeda singkat di sela aktivitas."
        elif risk_norm == "high":
            closing = "Segera kurangi beban kerja non-prioritas, ambil waktu pemulihan penuh, dan pertimbangkan berkonsultasi dengan profesional bila kelelahan berlanjut."
        else:
            closing = "Ambil jeda berkala di sela pekerjaan dan jaga batasan waktu istirahat agar stres tidak menumpuk."

        return f"{opening} {middle} {closing}", "rule_based_dynamic"
