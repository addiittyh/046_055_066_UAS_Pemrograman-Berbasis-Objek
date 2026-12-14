# Panduan demo LaundryKu, sekitar lima menit

Buka aplikasi dalam mode demo dan PowerPoint sebelum mulai. Gunakan data contoh baru jika ingin nomor pesanan serta total sama persis dengan gambar laporan. Siapkan juga models.py dan controller.py di VS Code. Nomor baris di laporan mengikuti versi yang dikumpulkan.

## Menit 0–1 — Masalah dan alur petugas

“Selamat pagi, Bapak/Ibu. Kami dari Kelompok 7 memperkenalkan LaundryKu. Saat pelanggan datang, petugas perlu tahu dua hal sekaligus: sampai mana cucian dikerjakan, dan apakah pelanggan sudah membayar. Kami menyimpan keduanya dalam satu pesanan.”

Tunjukkan pelanggan contoh. Di tab Pesanan pilih Ayu Demo, Cuci Setrika, dan berat 3. Tunjukkan estimasi Rp21.000, simpan, pilih baris baru, lalu majukan status ke Diproses.

## Menit 1–2 — Diagram dan enkapsulasi

“Satu pelanggan boleh memiliki beberapa pesanan. Setiap pesanan punya paling banyak satu pelunasan. Antarmuka mengirim perintah ke AplikasiLaundry. Setelah validasi bisnis, pengendali menyimpan data melalui PenyimpananJSON.”

Buka class Pelanggan di models.py. “Di sini __nama menyimpan data. Property nama memberi akses baca. Kalau saya mencoba menyimpan nama yang hanya berisi spasi, set_nama menolak perubahan. Inilah enkapsulasi: aturan perubahan tetap berada di dalam kelas.”

## Menit 2–3 — Pewarisan dan polimorfisme

Tunjukkan deklarasi CuciSetrika(LayananLaundry) dan super().__init__(). “Empat jenis layanan mewarisi validasi berat dan data tarif dari induk. Induk juga mendefinisikan kontrak hitung_biaya.”

Isi 0,5 kg tanpa membuat pesanan baru. Ganti layanan dari Cuci Kering ke Cuci Setrika lalu Express. Tunjukkan Rp2.500, Rp3.500, lalu Rp12.000. Buka controller.py baris 110. “Baris pemanggil ini sama. Python memilih implementasi milik objek layanan. Khusus Express, berat tagih minimal 1 kg. Perilaku berbeda pada operasi yang sama inilah polimorfisme.”

Tunjukkan juga Cuci Basah (1 jam), Cuci Kering (2 jam), dan Express (3 jam). Waktu otomatis terisi saat layanan dipilih.

## Menit 3–4 — Pembayaran simulasi

Kembali ke pesanan 3 kg melalui tab Kasir. Buka pembayaran dengan metode QRIS. “Ini simulasi lokal untuk demo. Kita memilih hasilnya sendiri.” Klik Uji gagal, tunjukkan bahwa tagihan masih tersedia, lalu buka lagi dan klik Uji berhasil.

“Riwayat sekarang memuat satu transaksi Rp21.000 untuk pesanan ini. Saldo awal demo Rp12.500 bertambah menjadi Rp33.500. Pesanan itu sudah hilang dari daftar tagihan yang bisa dibayar.”

## Menit 4–5 — Bukti dan penutup

Ekspor nota, buka di Notepad, tunjukkan ID pesanan dan ID transaksi. Kembali ke tab Pesanan dan tunjukkan status Diproses serta Lunas pada baris yang sama.

“Kami menguji tiga tarif layanan, validasi input, urutan status, upaya bayar dua kali, dan pembacaan ulang data. Sebelas pengujian otomatis lulus. Tantangan utamanya menjaga agar status lunas dan riwayat selalu sesuai. Karena itu, perubahan keduanya disimpan bersama.”

## Jika dosen bertanya

**Apa bedanya pewarisan dan polimorfisme?** Pewarisan terlihat dari relasi induk–turunan. Polimorfisme terlihat ketika satu pemanggilan hitung_biaya() memilih perilaku sesuai objek layanan saat program berjalan.

**Bagian mana yang protected?** _tarif_per_kg dan _validasi_berat adalah anggota internal yang dapat dipakai turunan. Satu garis bawah adalah konvensi Python. Dua garis bawah di depan __nama memicu name mangling.

**Apa bedanya gagal dan batal?** Pada simulasi ini, gagal mewakili hasil pembayaran ditolak, sedangkan batal adalah keputusan petugas. Pesan umpan balik berbeda. Keduanya mempertahankan tagihan dan riwayat.

**Kenapa memakai JSON?** Model ini untuk satu petugas pada satu komputer. JSON cukup untuk menyimpan dan membuka kembali data contoh tanpa instalasi server. Implementasi operasional multi-kasir membutuhkan penyimpanan dan pengendalian transaksi yang sesuai.
