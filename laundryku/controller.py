"""Layanan aplikasi / business logic LaundryKu."""
from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path
from typing import Iterable

from .models import (
    CuciBasah, CuciKering, CuciSetrika, Express, LayananLaundry,
    Pelanggan, Pesanan, Transaksi,
)
from .storage import PenyimpananJSON


class AplikasiLaundry:
    """Mengatur CRUD, pemesanan, perubahan status, dan pembayaran."""

    def __init__(self, data_path: str | Path) -> None:
        self._storage = PenyimpananJSON(data_path)
        self._terakhir = self._storage.muat()
        self._muat_objek(self._terakhir)

    def _muat_objek(self, data: dict) -> None:
        """Bangun indeks objek dari satu versi data yang sudah tersimpan."""
        self._pelanggan: dict[str, Pelanggan] = {x["id"]: Pelanggan.from_dict(x) for x in data["pelanggan"]}
        self._pesanan: dict[str, Pesanan] = {x["id"]: Pesanan.from_dict(x) for x in data["pesanan"]}
        self._transaksi: dict[str, Transaksi] = {x["id"]: Transaksi.from_dict(x) for x in data["transaksi"]}
        self._layanan = [CuciKering(), Express(), CuciBasah(), CuciSetrika()]

    def _simpan(self) -> None:
        data_baru = {
            "pelanggan": [x.to_dict() for x in self._pelanggan.values()],
            "pesanan": [x.to_dict() for x in self._pesanan.values()],
            "transaksi": [x.to_dict() for x in self._transaksi.values()],
        }
        try:
            self._storage.simpan(data_baru)
        except OSError:
            self._muat_objek(self._terakhir)
            raise
        self._terakhir = data_baru

    def _buat_id(self, prefix: str, existing: Iterable[str]) -> str:
        nomor = 1
        existing_set = set(existing)
        while f"{prefix}{nomor:04d}" in existing_set:
            nomor += 1
        return f"{prefix}{nomor:04d}"

    def daftar_layanan(self) -> list[LayananLaundry]:
        # Setiap objek diperlakukan melalui tipe induk (LayananLaundry).
        return list(self._layanan)

    def tarif_layanan(self) -> dict[str, int]:
        return {item.nama: item.tarif_per_kg for item in self._layanan}

    def daftar_pelanggan(self) -> list[Pelanggan]:
        return sorted(self._pelanggan.values(), key=lambda x: x.nama.lower())

    def cari_pelanggan(self, kata_kunci: str = "") -> list[Pelanggan]:
        key = kata_kunci.strip().lower()
        return [p for p in self.daftar_pelanggan() if key in p.nama.lower() or key in p.telepon.lower() or key in p.id.lower()]

    def tambah_pelanggan(self, nama: str, telepon: str, alamat: str) -> Pelanggan:
        pelanggan_id = self._buat_id("PLG", self._pelanggan.keys())
        pelanggan = Pelanggan(pelanggan_id, nama, telepon, alamat)
        self._pelanggan[pelanggan.id] = pelanggan
        self._simpan()
        return pelanggan

    def ubah_pelanggan(self, pelanggan_id: str, nama: str, telepon: str, alamat: str) -> Pelanggan:
        pelanggan = self._pelanggan.get(pelanggan_id)
        if pelanggan is None:
            raise ValueError("Pelanggan tidak ditemukan.")
        pelanggan.ubah_data(nama, telepon, alamat)
        self._simpan()
        return pelanggan

    def hapus_pelanggan(self, pelanggan_id: str) -> None:
        if pelanggan_id not in self._pelanggan:
            raise ValueError("Pelanggan tidak ditemukan.")
        if any(p.pelanggan_id == pelanggan_id for p in self._pesanan.values()):
            raise ValueError("Pelanggan memiliki riwayat pesanan. Data tidak dapat dihapus agar riwayat tetap utuh.")
        del self._pelanggan[pelanggan_id]
        self._simpan()

    def daftar_pesanan(self) -> list[Pesanan]:
        return sorted(self._pesanan.values(), key=lambda x: (x.tanggal, x.id), reverse=True)

    def cari_pesanan(self, kata_kunci: str = "") -> list[Pesanan]:
        key = kata_kunci.strip().lower()
        hasil = []
        for order in self.daftar_pesanan():
            nama = self._pelanggan.get(order.pelanggan_id).nama if order.pelanggan_id in self._pelanggan else ""
            if key in order.id.lower() or key in nama.lower() or key in order.status.lower():
                hasil.append(order)
        return hasil

    def nama_pelanggan(self, pelanggan_id: str) -> str:
        pelanggan = self._pelanggan.get(pelanggan_id)
        return pelanggan.nama if pelanggan else "Pelanggan tidak ditemukan"

    def buat_pesanan(self, pelanggan_id: str, nama_layanan: str, berat: float, catatan: str = "", *, tanggal=None, ambil_mulai="", ambil_sampai="") -> Pesanan:
        if pelanggan_id not in self._pelanggan:
            raise ValueError("Pilih pelanggan yang valid.")
        layanan = next((x for x in self.daftar_layanan() if x.nama == nama_layanan), None)
        if layanan is None:
            raise ValueError("Pilih jenis layanan yang valid.")
        # Polymorphism: controller memanggil nama method sama pada objek layanan berbeda.
        total = layanan.hitung_biaya(berat)
        pesanan_id = self._buat_id("ORD", self._pesanan.keys())
        # Pemanggil tanpa jadwal khusus mengikuti durasi layanan.
        if not ambil_mulai and not ambil_sampai:
            fmt = "%Y-%m-%d %H:%M"
            tanggal = tanggal or datetime.now().strftime(fmt)
            mulai = datetime.strptime(tanggal, fmt) + timedelta(minutes=layanan.durasi_menit)
            ambil_mulai = mulai.strftime(fmt)
            ambil_sampai = (mulai + timedelta(hours=1)).strftime(fmt)
        pesanan = Pesanan(
            pesanan_id, pelanggan_id, layanan.nama, berat, total, catatan=catatan,
            tanggal=tanggal, ambil_mulai=ambil_mulai, ambil_sampai=ambil_sampai,
        )
        self._pesanan[pesanan.id] = pesanan
        self._simpan()
        return pesanan

    def perbarui_status_berikutnya(self, pesanan_id: str) -> Pesanan:
        pesanan = self._pesanan.get(pesanan_id)
        if pesanan is None:
            raise ValueError("Pesanan tidak ditemukan.")
        index = Pesanan.URUTAN_STATUS.index(pesanan.status)
        if index >= len(Pesanan.URUTAN_STATUS) - 1:
            raise ValueError("Pesanan sudah mencapai status Selesai.")
        pesanan.set_status(Pesanan.URUTAN_STATUS[index + 1])
        self._simpan()
        return pesanan

    def daftar_transaksi(self) -> list[Transaksi]:
        return sorted(self._transaksi.values(), key=lambda x: (x.tanggal, x.id), reverse=True)

    def pesanan_belum_lunas(self) -> list[Pesanan]:
        return [x for x in self.daftar_pesanan() if not x.lunas]

    def simulasi_pembayaran(self, pesanan_id: str, metode: str, hasil: str) -> Transaksi | None:
        """Hanya persetujuan simulator yang menghasilkan transaksi lokal."""
        if hasil not in ("Berhasil", "Gagal", "Batal"):
            raise ValueError("Hasil simulasi tidak dikenal.")
        if hasil != "Berhasil":
            return None
        return self.catat_pembayaran(pesanan_id, metode)

    def catat_pembayaran(self, pesanan_id: str, metode: str) -> Transaksi:
        pesanan = self._pesanan.get(pesanan_id)
        if pesanan is None:
            raise ValueError("Pesanan tidak ditemukan.")
        if pesanan.lunas:
            raise ValueError("Pesanan ini sudah dibayar.")
        if metode not in ("Tunai", "Transfer", "QRIS"):
            raise ValueError("Pilih metode pembayaran yang tersedia.")
        transaksi_id = self._buat_id("TRX", self._transaksi.keys())
        transaksi = Transaksi(transaksi_id, pesanan.id, pesanan.total_biaya, metode)
        pesanan.tandai_lunas()
        self._transaksi[transaksi.id] = transaksi
        self._simpan()
        return transaksi

    def ringkasan(self) -> dict[str, int]:
        total = len(self._pesanan)
        selesai = sum(1 for x in self._pesanan.values() if x.status == "Selesai")
        belum_lunas = sum(1 for x in self._pesanan.values() if not x.lunas)
        pendapatan = sum(x.jumlah for x in self._transaksi.values())
        return {"pelanggan": len(self._pelanggan), "pesanan": total, "selesai": selesai, "belum_lunas": belum_lunas, "pendapatan": pendapatan}
