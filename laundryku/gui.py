"""Antarmuka grafis desktop LaundryKu menggunakan Tkinter."""
from __future__ import annotations

from datetime import datetime, timedelta
from tkinter import simpledialog
import tkinter as tk
import webbrowser
from html import escape
from tempfile import NamedTemporaryFile
from tkinter import ttk, messagebox, filedialog, font
from pathlib import Path

from .controller import AplikasiLaundry
from .models import Pesanan


class LaundryKuApp:
    """GUI untuk mengelola pelanggan, pesanan, status, dan transaksi."""

    BG = "#EDF2F8"
    SURFACE = "#FFFFFF"
    PRIMARY = "#2654B4"
    PRIMARY_DARK = "#173568"
    TEXT = "#172D48"
    MUTED = "#526880"
    BORDER = "#DCE5E7"

    def __init__(self, root: tk.Tk, data_path: str | Path) -> None:
        self.root = root
        self.service = AplikasiLaundry(data_path)
        self.root.title("LaundryKu | Sistem Pengelolaan Laundry")
        self.root.geometry(f"{min(1180, root.winfo_screenwidth()-32)}x{min(760, root.winfo_screenheight()-72)}")
        self.root.minsize(960, 605)
        self.root.configure(bg=self.BG)
        self._selected_customer_id: str | None = None
        self._selected_order_id: str | None = None
        families = {f.lower() for f in font.families(root)}
        self.font = next((f for f in ("Segoe UI", "Open Sans", "DejaVu Sans") if f.lower() in families), "Helvetica")
        self._build_style()
        self._build_layout()
        self.refresh_all()

    def _build_style(self) -> None:
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=self.BG)
        style.configure("Surface.TFrame", background=self.SURFACE)
        style.configure("TLabel", background=self.BG, foreground=self.TEXT, font=(self.font, 10))
        style.configure("Title.TLabel", background=self.BG, foreground=self.TEXT, font=(self.font, 22, "bold"))
        style.configure("Subtitle.TLabel", background=self.BG, foreground=self.MUTED, font=(self.font, 10))
        style.configure("CardTitle.TLabel", background=self.SURFACE, foreground=self.MUTED, font=(self.font, 9, "bold"))
        style.configure("CardValue.TLabel", background=self.SURFACE, foreground=self.TEXT, font=(self.font, 20, "bold"))
        style.configure("Section.TLabel", background=self.BG, foreground=self.TEXT, font=(self.font, 13, "bold"))
        style.configure("TButton", font=(self.font, 9, "bold"), padding=(12, 8))
        style.configure("Primary.TButton", background=self.PRIMARY, foreground="white", borderwidth=0)
        style.map("Primary.TButton", background=[("active", self.PRIMARY_DARK), ("disabled", "#9BB5B4")])
        style.configure("Secondary.TButton", background="#E0EAFA", foreground=self.PRIMARY_DARK, borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#D1E0FA")])
        style.configure("Danger.TButton", background="#FCEBEC", foreground="#A4373C", borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#F6DADC")])
        style.configure("TEntry", padding=7, fieldbackground="white")
        style.configure("TCombobox", padding=6, fieldbackground="white")
        style.configure("Treeview", background="white", fieldbackground="white", foreground=self.TEXT, rowheight=30, bordercolor=self.BORDER, font=(self.font, 9))
        style.configure("Treeview.Heading", background="#DCE6F4", foreground=self.TEXT, font=(self.font, 9, "bold"), padding=8)
        style.map("Treeview", background=[("selected", "#DDE8FF")], foreground=[("selected", self.TEXT)])
        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure("TNotebook.Tab", background="#DFE7F2", foreground=self.MUTED, padding=(18, 7), font=(self.font, 9, "bold"))
        style.map("TNotebook.Tab", background=[("selected", self.PRIMARY)], foreground=[("selected", "white")])

    def _build_layout(self) -> None:
        navy = "#132D53"
        header = tk.Frame(self.root, bg=navy, padx=26, pady=8)
        header.pack(fill="x")
        logo = tk.Canvas(header, width=53, height=53, bg=navy, highlightthickness=0)
        logo.pack(side="left", padx=(0, 13))
        logo.create_rectangle(5, 4, 47, 48, outline="#A8CEFF", width=2)
        logo.create_line(6, 15, 46, 15, fill="#A8CEFF", width=2)
        logo.create_oval(15, 20, 37, 42, outline="white", width=2)
        logo.create_line(16, 32, 21, 29, 29, 34, 36, 30, smooth=True, fill="#83CFFF", width=2)
        logo.create_line(10, 10, 20, 10, fill="white", width=2)
        brand = tk.Frame(header, bg=navy)
        brand.pack(side="left")
        tk.Label(brand, text="LaundryKu", font=(self.font, 22, "bold"), fg="white", bg=navy).pack(anchor="w")
        tk.Label(brand, text="Meja layanan laundry", font=(self.font, 10), fg="#C1D5F3", bg=navy).pack(anchor="w")

        summary = ttk.Frame(self.root, padding=(26, 7, 26, 7))
        summary.pack(fill="x")
        self.stat_labels: dict[str, ttk.Label] = {}
        stats = [("pelanggan", "Pelanggan"), ("pesanan", "Total Pesanan"), ("belum_lunas", "Belum Dibayar"), ("pendapatan", "Pembayaran Masuk")]
        for index, (key, label) in enumerate(stats):
            card = ttk.Frame(summary, style="Surface.TFrame", padding=(15, 7))
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 10, 0))
            summary.columnconfigure(index, weight=1)
            ttk.Label(card, text=label.upper(), style="CardTitle.TLabel").pack(anchor="w")
            value = ttk.Label(card, text="0", style="CardValue.TLabel")
            value.pack(anchor="w", pady=(2, 0))
            self.stat_labels[key] = value

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=26, pady=(0, 18))
        self.tab_customers = ttk.Frame(self.notebook, padding=13)
        self.tab_orders = ttk.Frame(self.notebook, padding=13)
        self.tab_transactions = ttk.Frame(self.notebook, padding=13)
        self.notebook.add(self.tab_customers, text="  Pelanggan  ")
        self.notebook.add(self.tab_orders, text="  Pesanan  ")
        self.notebook.add(self.tab_transactions, text="  Kasir  ")
        self._build_customer_tab()
        self._build_order_tab()
        self._build_transaction_tab()

    def _build_customer_tab(self) -> None:
        tab = self.tab_customers
        ttk.Label(tab, text="Data Pelanggan", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Tambah pelanggan baru atau pilih data pada tabel untuk mengubah dan menghapusnya.", style="Subtitle.TLabel").pack(anchor="w", pady=(2, 8))
        form = ttk.Frame(tab, style="Surface.TFrame", padding=14)
        form.pack(fill="x", pady=(0, 8))
        self.customer_name = tk.StringVar()
        self.customer_phone = tk.StringVar()
        self.customer_address = tk.StringVar()
        fields = [("Nama pelanggan", self.customer_name, 0), ("Nomor telepon", self.customer_phone, 1), ("Alamat", self.customer_address, 2)]
        for label, variable, col in fields:
            box = ttk.Frame(form, style="Surface.TFrame")
            box.grid(row=0, column=col, sticky="ew", padx=(0, 12))
            ttk.Label(box, text=label, background=self.SURFACE, foreground=self.MUTED).pack(anchor="w", pady=(0, 5))
            ttk.Entry(box, textvariable=variable, width=25).pack(fill="x")
            form.columnconfigure(col, weight=1)
        actions = ttk.Frame(form, style="Surface.TFrame")
        actions.grid(row=0, column=3, sticky="e", padx=(3, 0))
        ttk.Button(actions, text="Simpan", style="Primary.TButton", command=self._add_customer).pack(fill="x", pady=(0, 5))
        ttk.Button(actions, text="Perbarui", style="Secondary.TButton", command=self._update_customer).pack(fill="x", pady=(0, 5))
        ttk.Button(actions, text="Hapus", style="Danger.TButton", command=self._delete_customer).pack(fill="x")

        toolbar = ttk.Frame(tab)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text="Daftar pelanggan", style="Section.TLabel").pack(side="left")
        self.customer_search = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.customer_search, width=30)
        search.pack(side="right", padx=(8, 0))
        search.bind("<KeyRelease>", lambda _event: self._refresh_customers())
        ttk.Label(toolbar, text="Cari nama / telepon / ID:", style="Subtitle.TLabel").pack(side="right")
        columns = ("id", "nama", "telepon", "alamat")
        table = ttk.Frame(tab)
        self.customer_tree = ttk.Treeview(table, columns=columns, show="headings", height=12)
        for col, label, width in [("id", "ID PELANGGAN", 130), ("nama", "NAMA", 220), ("telepon", "TELEPON", 170), ("alamat", "ALAMAT", 430)]:
            self.customer_tree.heading(col, text=label)
            self.customer_tree.column(col, width=width, anchor="w")
        self._mount_table(table, self.customer_tree)
        self.customer_tree.bind("<<TreeviewSelect>>", self._select_customer)

    def _build_order_tab(self) -> None:
        tab = self.tab_orders
        ttk.Label(tab, text="Pesanan Laundry", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Pilih pelanggan, jenis layanan, dan berat. Sistem menghitung biaya secara otomatis.", style="Subtitle.TLabel").pack(anchor="w", pady=(2, 8))
        form = ttk.Frame(tab, style="Surface.TFrame", padding=14)
        form.pack(fill="x", pady=(0, 8))
        self.order_customer = tk.StringVar()
        self.order_service = tk.StringVar(value="Cuci Kering")
        self.order_weight = tk.StringVar()
        self.order_note = tk.StringVar()
        self.customer_lookup: dict[str, str] = {}
        labels = ["Pelanggan", "Jenis layanan", "Berat (kg)", "Catatan (opsional)"]
        for col, label in enumerate(labels):
            ttk.Label(form, text=label, background=self.SURFACE, foreground=self.MUTED).grid(row=0, column=col, sticky="w", padx=(0, 12), pady=(0, 5))
        self.order_customer_combo = ttk.Combobox(form, textvariable=self.order_customer, state="readonly", width=27)
        self.order_customer_combo.grid(row=1, column=0, sticky="ew", padx=(0, 12))
        service_combo = ttk.Combobox(form, textvariable=self.order_service, state="readonly", values=list(self.service.tarif_layanan().keys()), width=18)
        service_combo.grid(row=1, column=1, sticky="ew", padx=(0, 12))
        ttk.Entry(form, textvariable=self.order_weight, width=12).grid(row=1, column=2, sticky="ew", padx=(0, 12))
        ttk.Entry(form, textvariable=self.order_note, width=25).grid(row=1, column=3, sticky="ew", padx=(0, 12))
        for col in range(4):
            form.columnconfigure(col, weight=1)
        ttk.Button(form, text="Buat Pesanan", style="Primary.TButton", command=self._add_order).grid(row=1, column=4, sticky="e")
        jadwal = ttk.Frame(form, style="Surface.TFrame")
        jadwal.grid(row=4, column=0, columnspan=5, sticky="w", pady=(6, 0))
        ttk.Label(jadwal, text="Lama pengerjaan", background=self.SURFACE).pack(side="left")
        self.jam, self.menit = tk.StringVar(), tk.StringVar()
        self.order_service.trace_add("write", self._set_service_duration)
        self._set_service_duration()
        for var, unit in ((self.jam, "jam"), (self.menit, "menit")):
            ttk.Entry(jadwal, textvariable=var, width=4).pack(side="left", padx=4)
            ttk.Label(jadwal, text=unit, background=self.SURFACE).pack(side="left")
        self.tariff_hint = ttk.Label(form, text=self._tariff_text(), background=self.SURFACE, foreground=self.MUTED, font=(self.font, 8))
        self.quote = tk.StringVar(value="Estimasi biaya  —")
        ttk.Label(form, textvariable=self.quote, background=self.SURFACE, foreground=self.PRIMARY, font=(self.font, 10, "bold")).grid(row=3, column=0, columnspan=5, sticky="w", pady=(3, 0))
        for variable in (self.order_weight, self.order_service):
            variable.trace_add("write", self._update_quote)
        self.tariff_hint.grid(row=2, column=0, columnspan=5, sticky="w", pady=(9, 0))

        toolbar = ttk.Frame(tab)
        toolbar.pack(fill="x", pady=(0, 8))
        ttk.Label(toolbar, text="Riwayat pesanan", style="Section.TLabel").pack(side="left")
        self.order_search = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.order_search, width=30)
        search.pack(side="right", padx=(8, 0))
        search.bind("<KeyRelease>", lambda _event: self._refresh_orders())
        ttk.Label(toolbar, text="Cari ID / pelanggan / status:", style="Subtitle.TLabel").pack(side="right")
        columns = ("id", "pelanggan", "layanan", "berat", "total", "status", "pembayaran", "tanggal")
        table = ttk.Frame(tab)
        self.order_tree = ttk.Treeview(table, columns=columns, show="headings", height=10)
        headings = [("id", "ID PESANAN", 110), ("pelanggan", "PELANGGAN", 170), ("layanan", "LAYANAN", 130), ("berat", "BERAT", 80), ("total", "TOTAL BIAYA", 130), ("status", "STATUS", 125), ("pembayaran", "PEMBAYARAN", 110), ("tanggal", "TANGGAL", 145)]
        for col, title, width in headings:
            self.order_tree.heading(col, text=title)
            self.order_tree.column(col, width=width, anchor="w")
        self.order_tree.bind("<<TreeviewSelect>>", self._select_order)
        actions = ttk.Frame(tab)
        actions.pack(side="bottom", fill="x", pady=(10, 0))
        ttk.Button(actions, text="Perbarui Status Berikutnya", style="Secondary.TButton", command=self._advance_status).pack(side="left")
        ttk.Label(actions, text="Urutan: Diterima → Diproses → Siap Diambil → Selesai", style="Subtitle.TLabel").pack(side="left", padx=12)
        self.pickup_info = tk.StringVar(value="Pilih pesanan untuk melihat jadwal pengambilan.")
        ttk.Label(tab, textvariable=self.pickup_info, foreground=self.PRIMARY).pack(side="bottom", anchor="w")
        self._mount_table(table, self.order_tree)

    def _build_transaction_tab(self) -> None:
        tab = self.tab_transactions
        ttk.Label(tab, text="Kasir simulasi", style="Section.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Pilih tagihan untuk membuka simulasi pembayaran lokal.", style="Subtitle.TLabel").pack(anchor="w", pady=(2, 8))
        form = ttk.Frame(tab, style="Surface.TFrame", padding=14)
        form.pack(fill="x", pady=(0, 8))
        ttk.Label(form, text="Pesanan belum lunas", background=self.SURFACE, foreground=self.MUTED).grid(row=0, column=0, sticky="w", padx=(0, 12), pady=(0, 5))
        ttk.Label(form, text="Metode pembayaran", background=self.SURFACE, foreground=self.MUTED).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=(0, 5))
        self.payment_order = tk.StringVar()
        self.payment_method = tk.StringVar(value="QRIS")
        self.payment_order_combo = ttk.Combobox(form, textvariable=self.payment_order, state="readonly", width=48)
        self.payment_order_combo.grid(row=1, column=0, sticky="ew", padx=(0, 12))
        ttk.Combobox(form, textvariable=self.payment_method, state="readonly", values=["Tunai", "Transfer", "QRIS"], width=18).grid(row=1, column=1, sticky="ew", padx=(0, 12))
        ttk.Button(form, text="Buka pembayaran", style="Primary.TButton", command=self._record_payment).grid(row=1, column=2, sticky="e")
        form.columnconfigure(0, weight=2)
        form.columnconfigure(1, weight=1)
        ttk.Label(tab, text="Riwayat transaksi", style="Section.TLabel").pack(anchor="w", pady=(0, 8))
        footer = ttk.Frame(tab)
        footer.pack(side="bottom", fill="x", pady=(8, 0))
        self.payment_feedback = tk.StringVar(value="")
        ttk.Label(footer, textvariable=self.payment_feedback, foreground=self.PRIMARY_DARK).pack(side="left")
        ttk.Button(footer, text="Cetak bukti pembayaran", style="Primary.TButton",
                   command=self._print_receipt).pack(side="right", padx=(8, 0))
        ttk.Button(footer, text="Ekspor nota (.txt)", style="Secondary.TButton", command=self._export_receipt).pack(side="right")
        columns = ("id", "pesanan", "jumlah", "metode", "tanggal")
        table = ttk.Frame(tab)
        self.transaction_tree = ttk.Treeview(table, columns=columns, show="headings", height=14)
        for col, title, width in [("id", "ID TRANSAKSI", 150), ("pesanan", "ID PESANAN", 150), ("jumlah", "JUMLAH", 170), ("metode", "METODE", 160), ("tanggal", "TANGGAL", 200)]:
            self.transaction_tree.heading(col, text=title)
            self.transaction_tree.column(col, width=width, anchor="w")
        self._mount_table(table, self.transaction_tree)

    def _set_service_duration(self, *_args):
        """Isi ulang durasi hanya saat layanan diganti, bukan saat berat berubah."""
        for layanan in self.service.daftar_layanan():
            if layanan.nama == self.order_service.get():
                jam, menit = divmod(layanan.durasi_menit, 60)
                self.jam.set(str(jam))
                self.menit.set(str(menit))
                return

    def _update_quote(self, *_args) -> None:
        """Pratinjau dan penyimpanan memakai perhitungan dari objek layanan yang sama jenisnya."""
        try:
            berat = float(self.order_weight.get().replace(",", "."))
            layanan = next(x for x in self.service.daftar_layanan() if x.nama == self.order_service.get())
            biaya = self._format_rupiah(layanan.hitung_biaya(berat))
        except (ValueError, StopIteration):
            biaya = "—"
        self.quote.set(f"Estimasi biaya  {biaya}")

    def _mount_table(self, frame: ttk.Frame, tree: ttk.Treeview) -> None:
        """Sisakan ruang bagi kontrol tetap dan gulir daftar ketika jumlah baris bertambah."""
        frame.pack(fill="both", expand=True)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        scroll.pack(side="right", fill="y")
        tree.configure(yscrollcommand=scroll.set)
        tree.pack(side="left", fill="both", expand=True)

    def _tariff_text(self) -> str:
        rates = self.service.tarif_layanan()
        return "Tarif per kg: " + "  |  ".join(f"{name} Rp{value:,.0f}".replace(",", ".") for name, value in rates.items()) + "  ·  Express minimum 1 kg"

    def _format_rupiah(self, amount: int) -> str:
        return "Rp" + f"{amount:,.0f}".replace(",", ".")

    def _show_error(self, exc: Exception) -> None:
        messagebox.showerror("Tidak dapat memproses", str(exc), parent=self.root)

    def _add_customer(self) -> None:
        try:
            pelanggan = self.service.tambah_pelanggan(self.customer_name.get(), self.customer_phone.get(), self.customer_address.get())
            self.customer_name.set("")
            self.customer_phone.set("")
            self.customer_address.set("")
            self._selected_customer_id = None
            self.refresh_all()
            messagebox.showinfo("Berhasil", f"Data pelanggan {pelanggan.nama} berhasil disimpan dengan ID {pelanggan.id}.", parent=self.root)
        except Exception as exc:
            self._show_error(exc)

    def _select_customer(self, _event=None) -> None:
        selected = self.customer_tree.selection()
        if not selected:
            return
        values = self.customer_tree.item(selected[0], "values")
        self._selected_customer_id = values[0]
        self.customer_name.set(values[1])
        self.customer_phone.set(values[2])
        self.customer_address.set(values[3])

    def _update_customer(self) -> None:
        if not self._selected_customer_id:
            messagebox.showwarning("Pilih data", "Pilih pelanggan pada tabel terlebih dahulu.", parent=self.root)
            return
        try:
            self.service.ubah_pelanggan(self._selected_customer_id, self.customer_name.get(), self.customer_phone.get(), self.customer_address.get())
            self.refresh_all()
            messagebox.showinfo("Berhasil", "Data pelanggan berhasil diperbarui.", parent=self.root)
        except Exception as exc:
            self._show_error(exc)

    def _delete_customer(self) -> None:
        if not self._selected_customer_id:
            messagebox.showwarning("Pilih data", "Pilih pelanggan pada tabel terlebih dahulu.", parent=self.root)
            return
        if not messagebox.askyesno("Konfirmasi", "Hapus data pelanggan yang dipilih?", parent=self.root):
            return
        try:
            self.service.hapus_pelanggan(self._selected_customer_id)
            self._selected_customer_id = None
            self.customer_name.set("")
            self.customer_phone.set("")
            self.customer_address.set("")
            self.refresh_all()
        except Exception as exc:
            self._show_error(exc)

    def _refresh_customers(self) -> None:
        self._selected_customer_id = None
        for item in self.customer_tree.get_children():
            self.customer_tree.delete(item)
        for p in self.service.cari_pelanggan(self.customer_search.get()):
            self.customer_tree.insert("", "end", values=(p.id, p.nama, p.telepon, p.alamat))
        self._refresh_customer_choices()

    def _refresh_customer_choices(self) -> None:
        self.customer_lookup = {}
        values = []
        for p in self.service.daftar_pelanggan():
            label = f"{p.id} | {p.nama}"
            self.customer_lookup[label] = p.id
            values.append(label)
        self.order_customer_combo["values"] = values
        if self.order_customer.get() not in values:
            self.order_customer.set(values[0] if values else "")

    def _add_order(self) -> None:
        try:
            pelanggan_id = self.customer_lookup.get(self.order_customer.get())
            if not pelanggan_id:
                raise ValueError("Tambahkan atau pilih pelanggan terlebih dahulu.")
            berat = float(self.order_weight.get().replace(",", "."))
            try:
                jam, menit = int(self.jam.get()), int(self.menit.get())
                if jam < 0 or not 0 <= menit < 60:
                    raise ValueError()
            except ValueError:
                raise ValueError("Isi jam dengan bilangan bulat dan menit antara 0–59.")
            masuk = datetime.now().replace(second=0, microsecond=0)
            mulai = masuk + timedelta(hours=jam, minutes=menit)
            fmt = "%Y-%m-%d %H:%M"
            nilai = simpledialog.askstring("Jadwal pengambilan",
                "Periksa atau ubah tanggal dan jam mulai pengambilan (YYYY-MM-DD HH:MM).",
                initialvalue=mulai.strftime(fmt), parent=self.root)
            if nilai is None:
                return
            try:
                mulai = datetime.strptime(nilai.strip(), fmt)
            except ValueError:
                raise ValueError("Gunakan format tanggal dan jam YYYY-MM-DD HH:MM.")
            batas = simpledialog.askstring("Batas pengambilan",
                "Sampai tanggal dan jam berapa cucian bisa diambil? (YYYY-MM-DD HH:MM)",
                initialvalue=(mulai + timedelta(hours=1)).strftime(fmt), parent=self.root)
            if batas is None:
                return
            try:
                akhir = datetime.strptime(batas.strip(), fmt)
            except ValueError:
                raise ValueError("Gunakan format tanggal dan jam YYYY-MM-DD HH:MM.")
            order = self.service.buat_pesanan(pelanggan_id, self.order_service.get(), berat, self.order_note.get(),
                tanggal=masuk.strftime(fmt), ambil_mulai=mulai.strftime(fmt), ambil_sampai=akhir.strftime(fmt))
            self.order_weight.set("")
            self.order_note.set("")
            self.refresh_all()
            messagebox.showinfo("Pesanan dibuat", f"ID: {order.id}\nTotal biaya: {self._format_rupiah(order.total_biaya)}", parent=self.root)
        except Exception as exc:
            self._show_error(exc)

    def _refresh_orders(self) -> None:
        self._selected_order_id = None
        self.pickup_info.set("Pilih pesanan untuk melihat jadwal pengambilan.")
        for item in self.order_tree.get_children():
            self.order_tree.delete(item)
        for order in self.service.cari_pesanan(self.order_search.get()):
            self.order_tree.insert("", "end", values=(
                order.id, self.service.nama_pelanggan(order.pelanggan_id), order.layanan,
                f"{order.berat:g} kg", self._format_rupiah(order.total_biaya), order.status,
                "Lunas" if order.lunas else "Belum lunas", order.tanggal,
            ))
        self._refresh_payment_choices()

    def _select_order(self, _event=None) -> None:
        selected = self.order_tree.selection()
        if selected:
            self._selected_order_id = self.order_tree.item(selected[0], "values")[0]
            order = next(x for x in self.service.daftar_pesanan() if x.id == self._selected_order_id)
            self.pickup_info.set(f"Pengambilan: {order.jadwal_ambil}    ·    Waktu tunggu dari pesanan masuk: {order.durasi_tunggu}")

    def _advance_status(self) -> None:
        if not self._selected_order_id:
            messagebox.showwarning("Pilih pesanan", "Pilih satu pesanan pada tabel terlebih dahulu.", parent=self.root)
            return
        try:
            order = self.service.perbarui_status_berikutnya(self._selected_order_id)
            self.refresh_all()
            messagebox.showinfo("Status diperbarui", f"Pesanan {order.id} sekarang berstatus {order.status}.", parent=self.root)
        except Exception as exc:
            self._show_error(exc)

    def _refresh_payment_choices(self) -> None:
        values = []
        self._payment_lookup: dict[str, str] = {}
        for order in self.service.pesanan_belum_lunas():
            label = f"{order.id} | {self.service.nama_pelanggan(order.pelanggan_id)} | {self._format_rupiah(order.total_biaya)}"
            values.append(label)
            self._payment_lookup[label] = order.id
        self.payment_order_combo["values"] = values
        if self.payment_order.get() not in values:
            self.payment_order.set(values[0] if values else "")

    def _record_payment(self) -> None:
        pesanan_id = self._payment_lookup.get(self.payment_order.get())
        if not pesanan_id:
            messagebox.showwarning("Pilih pesanan", "Tidak ada pesanan belum lunas yang dipilih.", parent=self.root)
            return
        order = next(p for p in self.service.pesanan_belum_lunas() if p.id == pesanan_id)
        metode = self.payment_method.get()
        dialog = tk.Toplevel(self.root)
        dialog.title("Konfirmasi pembayaran simulasi")
        dialog.transient(self.root)
        dialog.resizable(False, False)
        dialog.configure(bg=self.SURFACE)
        dialog.geometry(f"+{self.root.winfo_rootx()+max(10,(self.root.winfo_width()-420)//2)}"
                        f"+{self.root.winfo_rooty()+max(10,(self.root.winfo_height()-330)//2)}")
        top = tk.Frame(dialog, bg=self.PRIMARY_DARK, padx=22, pady=16)
        top.pack(fill="x")
        tk.Label(top, text="Tagihan simulasi", bg=self.PRIMARY_DARK, fg="#CFDFFF",
                 font=(self.font, 10)).pack(anchor="w")
        tk.Label(top, text=self._format_rupiah(order.total_biaya), bg=self.PRIMARY_DARK,
                 fg="white", font=(self.font, 25, "bold")).pack(anchor="w")
        body = ttk.Frame(dialog, style="Surface.TFrame", padding=20)
        body.pack(fill="both")
        for row, (label, value) in enumerate([
            ("Pesanan", order.id), ("Pelanggan", self.service.nama_pelanggan(order.pelanggan_id)),
            ("Layanan", f"{order.layanan}  ·  {order.berat:g} kg"), ("Metode", metode)
        ]):
            ttk.Label(body, text=label, background=self.SURFACE, foreground=self.MUTED).grid(row=row, column=0, sticky="w", pady=2)
            ttk.Label(body, text=value, background=self.SURFACE).grid(row=row, column=1, sticky="w", padx=(18, 0))
        ttk.Label(body, text="Pilih hasil uji. Tidak ada uang yang dipindahkan.", background=self.SURFACE,
                  foreground=self.MUTED).grid(row=4, columnspan=2, pady=(13, 6), sticky="w")
        actions = ttk.Frame(dialog, style="Surface.TFrame", padding=(20, 0, 20, 18))
        actions.pack(fill="x")

        def selesaikan(hasil: str) -> None:
            """Perbarui ringkasan setelah keputusan kasir diterapkan oleh controller."""
            try:
                trx = self.service.simulasi_pembayaran(order.id, metode, hasil)
            except (OSError, ValueError) as exc:
                self._show_error(exc)
                return
            dialog.destroy()
            self.refresh_all()
            if trx:
                self.payment_feedback.set(f"{trx.id} tersimpan. Pesanan {order.id} lunas.")
                self.transaction_tree.selection_set(trx.id)
                self.transaction_tree.see(trx.id)
            else:
                self.payment_feedback.set(f"{order.id} · Pembayaran {hasil.lower()}. Tagihan tetap terbuka.")

        for label, hasil, style in [("Batal", "Batal", "Secondary"), ("Uji gagal", "Gagal", "Secondary"),
                                    ("Uji berhasil", "Berhasil", "Primary")]:
            ttk.Button(actions, text=label, style=f"{style}.TButton",
                       command=lambda pilihan=hasil: selesaikan(pilihan)).pack(side="left", padx=(0, 6))
        dialog.protocol("WM_DELETE_WINDOW", lambda: selesaikan("Batal"))
        dialog.bind("<Escape>", lambda _e: selesaikan("Batal"))
        dialog.grab_set()
        dialog.focus_set()

    def _selected_receipt(self):
        selected = self.transaction_tree.selection()
        if not selected:
            messagebox.showinfo("Pilih transaksi", "Klik satu transaksi pada riwayat kasir.", parent=self.root)
            return
        trx = next(x for x in self.service.daftar_transaksi() if x.id == selected[0])
        order = next(x for x in self.service.daftar_pesanan() if x.id == trx.pesanan_id)
        return trx, order

    def _print_receipt(self):
        receipt = self._selected_receipt()
        if not receipt:
            return
        trx, order = receipt
        fields = [("Nomor transaksi", trx.id), ("Tanggal", trx.tanggal),
                  ("Pesanan", order.id), ("Pelanggan", self.service.nama_pelanggan(order.pelanggan_id)),
                  ("Layanan", order.layanan), ("Berat", f"{order.berat:g} kg"),
                  ("Waktu tunggu", order.durasi_tunggu), ("Jadwal pengambilan", order.jadwal_ambil),
                  ("Metode", trx.metode), ("Total dibayar", self._format_rupiah(trx.jumlah))]
        rows = "".join(f"<tr><th>{label}</th><td>{escape(value)}</td></tr>" for label, value in fields)
        page = """<!doctype html><html lang="id"><meta charset="utf-8"><title>Bukti pembayaran LaundryKu</title>
<style>body{font:16px/1.5 system-ui;color:#163456;max-width:480px;margin:3em auto;padding:1em}
table{width:100%;border-collapse:collapse}th,td{padding:8px 0;border-bottom:1px solid #ddd}
th{text-align:left}td{text-align:right;overflow-wrap:anywhere}button{padding:10px 22px}
@media print{button{display:none}body{margin:0 auto}}</style>
<h1>LaundryKu</h1><h2>Bukti pembayaran</h2><p>Nota simulasi · Lunas</p><table>""" + rows + """</table>
<p>Bukti demonstrasi akademik. Tidak berlaku sebagai bukti transfer.</p>
<button onclick="window.print()">Cetak / Simpan PDF</button>
<script>window.addEventListener('load',()=>window.print())</script></html>"""
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".html", delete=False) as file:
                file.write(page)
            path = Path(file.name)
            if not webbrowser.open(path.as_uri()):
                messagebox.showinfo("Pratinjau cetak", f"Buka file ini di browser untuk mencetak:\n{path}", parent=self.root)
        except OSError as exc:
            self._show_error(exc)

    def _export_receipt(self) -> None:
        receipt = self._selected_receipt()
        if not receipt:
            return
        trx, order = receipt
        path = filedialog.asksaveasfilename(parent=self.root, defaultextension=".txt",
                                           filetypes=[("Nota teks", "*.txt")], initialfile=f"Nota_{trx.id}.txt")
        if not path:
            return
        isi = ["LAUNDRYKU", "NOTA SIMULASI • LUNAS", "", f"Nomor       {trx.id}",
               f"Tanggal     {trx.tanggal}", f"Pesanan     {order.id}",
               f"Pelanggan   {self.service.nama_pelanggan(order.pelanggan_id)}",
               f"Layanan     {order.layanan}", f"Berat       {order.berat:g} kg",
               f"Waktu tunggu  {order.durasi_tunggu}", f"Pengambilan   {order.jadwal_ambil}",
               f"Metode      {trx.metode}", f"Total       {self._format_rupiah(trx.jumlah)}",
               "", "Bukti demonstrasi akademik. Tidak berlaku sebagai bukti transfer."]
        try:
            Path(path).write_text("\n".join(isi) + "\n", encoding="utf-8-sig")
        except OSError as exc:
            self._show_error(exc)
            return
        self.payment_feedback.set(f"Nota {trx.id} berhasil diekspor.")

    def _refresh_transactions(self) -> None:
        for item in self.transaction_tree.get_children():
            self.transaction_tree.delete(item)
        for trx in self.service.daftar_transaksi():
            self.transaction_tree.insert("", "end", iid=trx.id, values=(trx.id, trx.pesanan_id, self._format_rupiah(trx.jumlah), trx.metode, trx.tanggal))

    def refresh_all(self) -> None:
        self._refresh_customers()
        self._refresh_orders()
        self._refresh_transactions()
        summary = self.service.ringkasan()
        self.stat_labels["pelanggan"].configure(text=str(summary["pelanggan"]))
        self.stat_labels["pesanan"].configure(text=str(summary["pesanan"]))
        self.stat_labels["belum_lunas"].configure(text=str(summary["belum_lunas"]))
        self.stat_labels["pendapatan"].configure(text=self._format_rupiah(summary["pendapatan"]))
