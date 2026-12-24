"""Case 2: 50 million hospital documents. Inputs are invented."""
import math

from calc_tools import show


def results() -> dict[str, float]:
    docs, patients = 50e6, 4e6
    chunks_doc = math.ceil((1_200 - 50) / (400 - 50))
    chunks = docs * chunks_doc
    raw = chunks * 1_024 * 4
    links = chunks * 16 * 2 * 4 * 1.2
    int8, bits = chunks * 1_024, chunks * 1_024 / 8
    tokens = docs * (1_200 + (chunks_doc - 1) * 50)
    return {
        "chunks_per_doc": chunks_doc, "chunks_m": chunks / 1e6,
        "float_gb": raw / 1e9, "links_gb": links / 1e9,
        "float_total_gb": (raw + links) / 1e9,
        "int8_only_gb": int8 / 1e9,
        "int8_total_gb": (int8 + links) / 1e9,
        "bits_total_gb": (bits + links) / 1e9,
        "text_gb": chunks * 400 * 4 / 1e9,
        "docs_per_patient": docs / patients,
        "chunks_per_patient": chunks / patients,
        "tokens_per_patient_at_most": chunks / patients * 400,
        "doctor_200_patients_chunks": 200 * chunks / patients,
        "big_patient_chunks": 2_000 * chunks_doc,
        "big_patient_multiplications_m": 2_000 * chunks_doc * 1_024 / 1e6,
        "questions_per_second_peak": 60_000 * 0.15 / 3_600,
        "embed_tokens_bn": tokens / 1e9,
        "embed_cost_at_0_02": tokens / 1e6 * 0.02,
        "embed_cost_at_0_15": tokens / 1e6 * 0.15,
        "active_docs_m": docs * 0.2 / 1e6,
        "scan_pages_m": docs * 0.3 * 2 / 1e6,
        "ocr_days_100_workers": docs * 0.3 * 2 * 2 / 100 / 86_400,
        "leak_limit_1000_tests": 3 / 1_000,
    }


if __name__ == "__main__":
    show(results())
