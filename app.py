"""Jalankan aplikasi desktop LaundryKu.

Contoh:
    python app.py
    python app.py --data data/demo.json
"""
from __future__ import annotations

import argparse
import shutil
from contextlib import contextmanager
from pathlib import Path
import tkinter as tk
from tkinter import messagebox

from laundryku.gui import LaundryKuApp


@contextmanager
def kunci_sesi(path: Path):
    """Kunci berkas per lokasi data selama GUI terbuka agar dua kasir tidak saling menimpa."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix(path.suffix + ".lock").open("a+b") as lock:
        if lock.tell() == 0:
            lock.write(b"0")
            lock.flush()
        lock.seek(0)
        try:
            import os
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("Data ini sedang dipakai. Tutup jendela LaundryKu yang lain.") from exc
        yield


def main() -> None:
    parser = argparse.ArgumentParser(description="Aplikasi Sistem Pengelolaan LaundryKu")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parent / "data/laundryku.json", help="Lokasi file data JSON")
    parser.add_argument("--demo", action="store_true", help="Gunakan salinan data contoh")
    args = parser.parse_args()
    folder = Path(__file__).resolve().parent / "data"
    path = folder / "sesi_demo.json" if args.demo else args.data.resolve()
    root = tk.Tk()
    try:
        with kunci_sesi(path):
            if args.demo and not path.exists():
                shutil.copyfile(folder / "demo.json", path)
            LaundryKuApp(root, path)
            root.mainloop()
    except Exception as exc:
        messagebox.showerror("LaundryKu tidak dapat dibuka", str(exc))
        root.destroy()
        return


if __name__ == "__main__":
    main()
