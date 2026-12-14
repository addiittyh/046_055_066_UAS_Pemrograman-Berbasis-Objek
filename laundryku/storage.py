"""Penyimpanan lokal berbasis JSON."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class PenyimpananJSON:
    """Membaca dan menulis kumpulan data LaundryKu ke satu file JSON."""

    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def muat(self) -> dict[str, list[dict[str, Any]]]:
        if not self.path.exists():
            return {"pelanggan": [], "pesanan": [], "transaksi": []}
        try:
            with self.path.open("r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict):
                raise ValueError("Struktur file data harus berupa objek JSON.")
            return {
                "pelanggan": data.get("pelanggan", []),
                "pesanan": data.get("pesanan", []),
                "transaksi": data.get("transaksi", []),
            }
        except (json.JSONDecodeError, OSError) as exc:
            raise RuntimeError(f"File data tidak dapat dibaca: {exc}") from exc

    def simpan(self, data: dict[str, list[dict[str, Any]]]) -> None:
        # Tulis ke file sementara terlebih dahulu agar data utama tidak setengah tertulis.
        temp_path = self.path.with_suffix(self.path.suffix + ".tmp")
        with temp_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
        temp_path.replace(self.path)
