"""Model domain LaundryKu: pelanggan, layanan, pesanan, dan transaksi."""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime
import math
import re
from typing import Any


class Pelanggan:
    """Menyimpan identitas pelanggan dengan atribut private dan validasi."""

    def __init__(self, pelanggan_id: str, nama: str, telepon: str, alamat: str) -> None:
        self.__id = str(pelanggan_id).strip()
        self.__nama = ""
        self.__telepon = ""
        self.__alamat = ""
        self.set_nama(nama)
        self.set_telepon(telepon)
        self.set_alamat(alamat)

    @property
    def id(self) -> str:
        return self.__id

    @property
    def nama(self) -> str:
        return self.__nama

    @property
    def telepon(self) -> str:
        return self.__telepon

    @property
    def alamat(self) -> str:
        return self.__alamat

    def set_nama(self, nama: str) -> None:
        nama = str(nama).strip()
        if not nama:
            raise ValueError("Nama pelanggan tidak boleh kosong.")
        self.__nama = nama

    def set_telepon(self, telepon: str) -> None:
        telepon = str(telepon).strip()
        angka = telepon.replace(" ", "").replace("-", "")
        if not re.fullmatch(r"\+?[0-9]{8,15}", angka):
            raise ValueError("Nomor telepon harus berisi 8 sampai 15 digit (boleh diawali +).")
        self.__telepon = telepon

    def set_alamat(self, alamat: str) -> None:
        alamat = str(alamat).strip()
        if not alamat:
            raise ValueError("Alamat pelanggan tidak boleh kosong.")
        self.__alamat = alamat

    def ubah_data(self, nama: str, telepon: str, alamat: str) -> None:
        # Validasi seluruh perubahan sebelum mengganti identitas lama.
        baru = Pelanggan(self.id, nama, telepon, alamat)
        self.__nama, self.__telepon, self.__alamat = baru.nama, baru.telepon, baru.alamat

    def to_dict(self) -> dict[str, str]:
        return {"id": self.id, "nama": self.nama, "telepon": self.telepon, "alamat": self.alamat}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Pelanggan":
        return cls(data["id"], data["nama"], data["telepon"], data["alamat"])


class LayananLaundry(ABC):
    """Kelas induk abstrak untuk seluruh jenis layanan laundry."""

    def __init__(self, nama: str, tarif_per_kg: int, durasi_menit: int) -> None:
        self.durasi_menit = durasi_menit
        self._nama = str(nama)
        self._tarif_per_kg = int(tarif_per_kg)
        if self._tarif_per_kg <= 0:
            raise ValueError("Tarif layanan harus lebih dari nol.")

    @property
    def nama(self) -> str:
        return self._nama

    @property
    def tarif_per_kg(self) -> int:
        return self._tarif_per_kg

    @abstractmethod
    def hitung_biaya(self, berat: float) -> int:
        """Menghitung biaya sesuai aturan masing-masing layanan."""
        raise NotImplementedError

    def _validasi_berat(self, berat: float) -> float:
        berat = float(berat)
        if not math.isfinite(berat) or not 0.01 <= berat <= 1000:
            raise ValueError("Masukkan berat antara 0,01 dan 1.000 kg.")
        return berat


class CuciKering(LayananLaundry):
    """Layanan cuci dan kering; tarif contoh Rp5.000/kg."""

    def __init__(self, tarif_per_kg: int = 5000) -> None:
        super().__init__("Cuci Kering", tarif_per_kg, durasi_menit=120)

    def hitung_biaya(self, berat: float) -> int:
        return round(self._validasi_berat(berat) * self.tarif_per_kg)


class CuciSetrika(LayananLaundry):
    """Layanan cuci dan setrika; tarif contoh Rp7.000/kg."""

    def __init__(self, tarif_per_kg: int = 7000) -> None:
        super().__init__("Cuci Setrika", tarif_per_kg, durasi_menit=150)

    def hitung_biaya(self, berat: float) -> int:
        return round(self._validasi_berat(berat) * self.tarif_per_kg)


class Express(LayananLaundry):
    """Layanan express; tarif contoh Rp12.000/kg."""

    def __init__(self, tarif_per_kg: int = 12000) -> None:
        super().__init__("Express", tarif_per_kg, durasi_menit=180)

    def hitung_biaya(self, berat: float) -> int:
        # Tarif prioritas memiliki minimum penagihan satu kilogram.
        berat_tagih = max(1.0, self._validasi_berat(berat))
        return round(berat_tagih * self.tarif_per_kg)


class CuciBasah(LayananLaundry):
    """Cuci tanpa pengeringan dengan estimasi satu jam."""

    def __init__(self, tarif_per_kg: int = 4000) -> None:
        super().__init__("Cuci Basah", tarif_per_kg, durasi_menit=60)

    def hitung_biaya(self, berat: float) -> int:
        return round(self._validasi_berat(berat) * self.tarif_per_kg)


class Pesanan:
    """Data pesanan. Status hanya dapat bergerak maju mengikuti alur."""

    URUTAN_STATUS = ("Diterima", "Diproses", "Siap Diambil", "Selesai")

    def __init__(
        self,
        pesanan_id: str,
        pelanggan_id: str,
        layanan: str,
        berat: float,
        total_biaya: int,
        status: str = "Diterima",
        tanggal: str | None = None,
        catatan: str = "",
        lunas: bool = False,
        ambil_mulai: str = "",
        ambil_sampai: str = "",
    ) -> None:
        self.__id = str(pesanan_id)
        self.__pelanggan_id = str(pelanggan_id)
        self.__layanan = str(layanan)
        self.__berat = 0.0
        self.__total_biaya = 0
        self.__status = "Diterima"
        self.__tanggal = tanggal or datetime.now().strftime("%Y-%m-%d %H:%M")
        self.ambil_mulai = ambil_mulai
        self.ambil_sampai = ambil_sampai
        if ambil_mulai or ambil_sampai:
            masuk, mulai, akhir = (datetime.strptime(v, "%Y-%m-%d %H:%M") for v in (self.__tanggal, ambil_mulai, ambil_sampai))
            if mulai < masuk or akhir <= mulai:
                raise ValueError("Awal pengambilan harus sesudah atau sama dengan waktu masuk. Akhir harus setelah awal.")
        self.__catatan = str(catatan).strip()
        self.__lunas = bool(lunas)
        self.set_berat(berat)
        self.set_total_biaya(total_biaya)
        self.set_status(status, izinkan_mundur=True)

    @property
    def id(self) -> str:
        return self.__id

    @property
    def pelanggan_id(self) -> str:
        return self.__pelanggan_id

    @property
    def layanan(self) -> str:
        return self.__layanan

    @property
    def berat(self) -> float:
        return self.__berat

    @property
    def total_biaya(self) -> int:
        return self.__total_biaya

    @property
    def status(self) -> str:
        return self.__status

    @property
    def tanggal(self) -> str:
        return self.__tanggal

    @property
    def catatan(self) -> str:
        return self.__catatan

    @property
    def lunas(self) -> bool:
        return self.__lunas

    def set_berat(self, berat: float) -> None:
        berat = float(berat)
        if not math.isfinite(berat) or not 0.01 <= berat <= 1000:
            raise ValueError("Masukkan berat antara 0,01 dan 1.000 kg.")
        self.__berat = berat

    def set_total_biaya(self, total_biaya: int) -> None:
        total_biaya = int(total_biaya)
        if total_biaya < 0:
            raise ValueError("Total biaya tidak boleh negatif.")
        self.__total_biaya = total_biaya

    def set_status(self, status: str, izinkan_mundur: bool = False) -> None:
        status = str(status)
        if status not in self.URUTAN_STATUS:
            raise ValueError("Status pesanan tidak dikenal.")
        if not izinkan_mundur:
            current_index = self.URUTAN_STATUS.index(self.__status)
            new_index = self.URUTAN_STATUS.index(status)
            if new_index < current_index:
                raise ValueError("Status pesanan tidak dapat dimundurkan.")
            if new_index > current_index + 1:
                raise ValueError("Status harus diperbarui satu tahap pada satu waktu.")
        self.__status = status

    @property
    def durasi_tunggu(self):
        if not self.ambil_mulai:
            return "Belum dijadwalkan"
        fmt = "%Y-%m-%d %H:%M"
        delta = datetime.strptime(self.ambil_mulai, fmt) - datetime.strptime(self.tanggal, fmt)
        jam, menit = divmod(int(delta.total_seconds() // 60), 60)
        return f"{jam} jam {menit} menit"

    @property
    def jadwal_ambil(self):
        if not self.ambil_mulai:
            return "Belum dijadwalkan"
        fmt = "%Y-%m-%d %H:%M"
        mulai, akhir = (datetime.strptime(v, fmt) for v in (self.ambil_mulai, self.ambil_sampai))
        akhir_fmt = "%H:%M" if mulai.date() == akhir.date() else "%d/%m/%Y %H:%M"
        return f"{mulai:%d/%m/%Y %H:%M} – {akhir.strftime(akhir_fmt)}"

    def tandai_lunas(self) -> None:
        self.__lunas = True

    def to_dict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "pelanggan_id": self.pelanggan_id,
            "layanan": self.layanan,
            "berat": self.berat,
            "total_biaya": self.total_biaya,
            "status": self.status,
            "tanggal": self.tanggal,
            "catatan": self.catatan,
            "lunas": self.lunas,
            "ambil_mulai": self.ambil_mulai, "ambil_sampai": self.ambil_sampai,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Pesanan":
        return cls(
            data["id"], data["pelanggan_id"], data["layanan"], data["berat"],
            data["total_biaya"], data.get("status", "Diterima"), data.get("tanggal"),
            data.get("catatan", ""), data.get("lunas", False), data.get("ambil_mulai", ""), data.get("ambil_sampai", ""),
        )


class Transaksi:
    """Catatan pembayaran yang terhubung dengan satu pesanan."""

    def __init__(self, transaksi_id: str, pesanan_id: str, jumlah: int, metode: str, tanggal: str | None = None) -> None:
        self.__id = str(transaksi_id)
        self.__pesanan_id = str(pesanan_id)
        self.__jumlah = int(jumlah)
        self.__metode = str(metode)
        self.__tanggal = tanggal or datetime.now().strftime("%Y-%m-%d %H:%M")
        if self.__jumlah <= 0:
            raise ValueError("Jumlah transaksi harus lebih dari nol.")
        if not self.__metode.strip():
            raise ValueError("Metode pembayaran harus dipilih.")

    @property
    def id(self) -> str:
        return self.__id

    @property
    def pesanan_id(self) -> str:
        return self.__pesanan_id

    @property
    def jumlah(self) -> int:
        return self.__jumlah

    @property
    def metode(self) -> str:
        return self.__metode

    @property
    def tanggal(self) -> str:
        return self.__tanggal

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "pesanan_id": self.pesanan_id, "jumlah": self.jumlah, "metode": self.metode, "tanggal": self.tanggal}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaksi":
        return cls(data["id"], data["pesanan_id"], data["jumlah"], data["metode"], data.get("tanggal"))
