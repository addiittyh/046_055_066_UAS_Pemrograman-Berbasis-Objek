# LaundryKu — UAS Pemrograman Berorientasi Objek

Proyek Kelompok 7, D4 Manajemen Informatika, Fakultas Vokasi, Universitas Negeri Surabaya. Aplikasi desktop Python/Tkinter untuk pelanggan, pesanan, tahap pengerjaan, dan kasir simulasi.

## Buka di Windows

1. Ekstrak seluruh ZIP. Masuk ke folder **LaundryKu** yang berisi `app.py`.
2. Gunakan Python 3.10 atau lebih baru dengan Tkinter. Jika perlu memeriksa Tkinter, buka terminal di folder ini dan jalankan `py -3 -m tkinter`. Tutup jendela uji.
3. Klik dua kali **Buka_LaundryKu_Demo.bat**. Untuk mulai dari data kerja kosong, jalankan **Buka_LaundryKu.bat**. Pilih satu jendela untuk setiap file data.
4. Dari terminal, perintah setara adalah `py -3 app.py --demo` atau `py -3 app.py`. Jika perintah py tidak tersedia, gunakan `python app.py --demo`. Di Linux/macOS gunakan `python3 app.py --demo` dengan Tkinter terpasang. Aplikasi menggunakan pustaka standar Python.

## Coba satu transaksi

1. Pada tab Pesanan, pilih **Ayu Demo**, **Cuci Setrika**, dan **3 kg**. Estimasi menampilkan Rp21.000.
2. Klik **Buat Pesanan**, lalu konfirmasi waktu mulai dan batas akhir pengambilan. Pada sesi demo baru pesanan ini bernomor ORD0004. Pilih baris itu dan klik **Perbarui Status Berikutnya** agar tahapnya menjadi Diproses.
3. Buka **Kasir**, pilih nomor pesanan tadi, pilih QRIS dan **Buka pembayaran**. Klik **Uji gagal**. Tagihan tetap tersedia. Percobaan dengan **Batal** memberi efek yang sama.
4. Buka tagihan lagi dan pilih **Uji berhasil**. Riwayat mencatat Rp21.000. Total pembayaran masuk di sesi demo baru berubah dari Rp12.500 menjadi Rp33.500. Status pengerjaan tetap Diproses.
5. Dengan transaksi terpilih, klik **Ekspor nota (.txt)**. Buka file menggunakan Notepad. Semua pembayaran adalah simulasi lokal. QRIS dan Transfer tidak menghubungi bank atau memerlukan pemindaian.
6. Tutup dan buka kembali aplikasi menggunakan mode yang sama untuk memeriksa riwayat.

Mode demo menyalin data/demo.json ke data/sesi_demo.json pada pembukaan pertama. ID berikutnya dan saldo contoh berubah setelah latihan. Untuk mengulang dari awal sambil menjaga hasil latihan, tutup aplikasi, pindahkan atau ganti nama sesi_demo.json, lalu buka mode demo lagi. Data kerja biasa tersimpan di data/laundryku.json.

## Peta kode

- `app.py` memulai Tkinter, memilih data dan mengunci berkas untuk satu sesi aktif.
- `laundryku/gui.py` menangani formulir, tabel, dialog kasir, dan ekspor nota.
- `laundryku/models.py` mendefinisikan Pelanggan, Pesanan, Transaksi, LayananLaundry dan empat turunannya.
- `laundryku/controller.py` menangani pemilihan layanan, pencarian, CRUD, status, pembayaran, dan ringkasan.
- `laundryku/storage.py` membaca JSON dan menyimpan perubahan melalui berkas sementara.

## Dokumentasi dan pengujian

Laporan PDF dan Word, presentasi PowerPoint dan PDF, serta panduan demo ada di folder **docs**. PowerPoint memuat catatan pembicara pada setiap slide. Diagram kelas dan alur aplikasi ada dalam laporan. Buka Bab III untuk penjelasan private, protected, public, pewarisan, overriding, dan contoh perhitungan.

Untuk mengulang uji model dan pengendali dari folder proyek:

    py -3 -m unittest discover -s tests -v

Pada Linux/macOS gunakan python3 sebagai pengganti py -3. Pengujian memakai folder sementara. Data latihan tetap terpisah.

## Pengumpulan lewat Git

Arsip pengiriman memuat berkas **Riwayat_LaundryKu.bundle** di sebelah folder proyek. Berkas itu memuat branch main dan riwayat commit lokal. Untuk menyalin proyek bersama riwayatnya, jalankan dari folder yang berisi bundle:

    git clone -b main Riwayat_LaundryKu.bundle LaundryKu-Git
    cd LaundryKu-Git
    git log --oneline

Jika repositori yang ditentukan dosen masih kosong, ganti URL_REPOSITORI_DOSEN dengan URL aslinya:

    git remote set-url origin URL_REPOSITORI_DOSEN
    git push -u origin main

Jika repositori tujuan sudah memiliki README, commit tugas lain, atau aturan branch khusus, gunakan clone repositori tujuan. Dari dalam clone itu, ambil branch proyek dari bundle menggunakan path relatif atau absolut yang tepat, lalu gabungkan pada branch tugas sesuai instruksi dosen. Contoh untuk branch tujuan yang sedang aktif:

    git fetch "../Riwayat_LaundryKu.bundle" main
    git merge --allow-unrelated-histories --no-ff FETCH_HEAD -m "Gabungkan proyek LaundryKu UAS PBO"
    git status

Jika ada konflik, periksa berkas, pertahankan isi yang dibutuhkan dari kedua proyek, lalu selesaikan merge sebelum push. Setelah push ke branch yang diminta, periksa app.py dan docs/Laporan_LaundryKu.pdf dapat dibuka dari repositori tujuan. Riwayat commit di paket mencatat pekerjaan penyusunan paket ini.

## Jadwal pengambilan
Pilih jenis layanan di tab Pesanan. Durasi otomatis untuk Cuci Kering 2 jam, Express 3 jam, Cuci Basah 1 jam, dan Cuci Setrika 2 jam 30 menit. Tarif contoh Cuci Basah Rp4.000/kg. Sesuaikan jam dan menit jika perlu, klik Buat Pesanan, lalu konfirmasi tanggal/jam awal dan akhir pengambilan. Pilih baris pesanan untuk melihat jadwal dan waktu tunggu. Kedua informasi ikut tercantum pada bukti cetak serta nota teks.
