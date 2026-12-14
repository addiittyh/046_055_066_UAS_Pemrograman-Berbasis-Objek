"""Uji regresi aturan layanan, integritas data, dan kasir tanpa GUI."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from laundryku.controller import AplikasiLaundry
from laundryku.models import CuciKering, CuciSetrika, Express


class UjiLaundryKu(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.json"
        self.app = AplikasiLaundry(self.path)
        self.p = self.app.tambah_pelanggan("Ayu Demo", "00000001", "Blok Contoh")

    def order(self):
        return self.app.buat_pesanan(self.p.id, "Cuci Setrika", 3)

    def test_pencarian_ubah_dan_hapus(self):
        self.app.ubah_pelanggan(self.p.id, "Ayu Baru", "00000002", "Blok B")
        self.assertEqual([self.p.id], [x.id for x in self.app.cari_pelanggan("baru")])
        self.app.hapus_pelanggan(self.p.id)
        self.assertEqual([], self.app.daftar_pelanggan())

    def test_edit_tidak_setengah_tersimpan(self):
        with self.assertRaises(ValueError):
            self.app.ubah_pelanggan(self.p.id, "Nama baru", "1", "Blok B")
        self.assertEqual(self.p.nama, "Ayu Demo")

    def test_tarif_polimorfik(self):
        layanan = [CuciKering(), CuciSetrika(), Express()]
        self.assertEqual([15000, 21000, 36000], [x.hitung_biaya(3) for x in layanan])
        self.assertEqual([2500, 3500, 12000], [x.hitung_biaya(0.5) for x in layanan])

    def test_berat_tidak_valid(self):
        for berat in (0, -1, 0.001, 1001, float("nan"), float("inf")):
            with self.subTest(berat=berat), self.assertRaises(ValueError):
                self.app.buat_pesanan(self.p.id, "Express", berat)
        self.assertEqual([], self.app.daftar_pesanan())

    def test_status_berurutan(self):
        order = self.order()
        with self.assertRaises(ValueError):
            order.set_status("Selesai")
        for tahap in ("Diproses", "Siap Diambil", "Selesai"):
            self.assertEqual(self.app.perbarui_status_berikutnya(order.id).status, tahap)
        with self.assertRaises(ValueError):
            self.app.perbarui_status_berikutnya(order.id)

    def test_riwayat_pelanggan_terjaga(self):
        self.order()
        with self.assertRaises(ValueError):
            self.app.hapus_pelanggan(self.p.id)

    def test_gagal_dan_batal(self):
        order = self.order()
        before = self.path.read_bytes()
        for hasil in ("Gagal", "Batal"):
            self.assertIsNone(self.app.simulasi_pembayaran(order.id, "QRIS", hasil))
            self.assertEqual(self.path.read_bytes(), before)
        self.assertFalse(order.lunas)
        self.assertEqual([], self.app.daftar_transaksi())

    def test_sukses_dan_cegah_duplikat(self):
        order = self.order()
        trx = self.app.simulasi_pembayaran(order.id, "QRIS", "Berhasil")
        self.assertTrue(order.lunas)
        self.assertEqual(trx.jumlah, 21000)
        with self.assertRaises(ValueError):
            self.app.simulasi_pembayaran(order.id, "QRIS", "Berhasil")
        self.assertEqual(self.app.ringkasan()["pendapatan"], 21000)

    def test_buka_ulang(self):
        order = self.order()
        self.app.simulasi_pembayaran(order.id, "Transfer", "Berhasil")
        ulang = AplikasiLaundry(self.path)
        self.assertTrue(ulang.daftar_pesanan()[0].lunas)
        self.assertEqual(ulang.daftar_transaksi()[0].pesanan_id, order.id)

    def test_simpan_gagal_dapat_diulang(self):
        order = self.order()
        with patch.object(self.app._storage, "simpan", side_effect=OSError("gagal tulis")):
            with self.assertRaises(OSError):
                self.app.simulasi_pembayaran(order.id, "Tunai", "Berhasil")
        self.assertEqual([], self.app.daftar_transaksi())
        self.assertFalse(self.app.daftar_pesanan()[0].lunas)
        self.assertEqual(self.app.simulasi_pembayaran(order.id, "Tunai", "Berhasil").jumlah, 21000)

    def test_data_contoh_kompatibel(self):
        sumber = Path(__file__).resolve().parents[1] / "data" / "demo.json"
        self.path.write_text(json.dumps(json.loads(sumber.read_text())), encoding="utf-8")
        app = AplikasiLaundry(self.path)
        self.assertEqual(app.ringkasan()["pendapatan"], 12500)
        self.assertEqual(2, len(app.pesanan_belum_lunas()))
