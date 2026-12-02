import argparse
import ctypes
import json
import os
import platform
import subprocess
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

AYAR_DOSYASI = Path.home() / ".proje_iskeletleri.json"

VARSAYILAN_SABLONLAR = {
    "Python Uygulama İskeleti": [
        "src/__init__.py",
        "src/main.py",
        "tests/test_main.py",
        "data/",
        "docs/",
        "README.md",
        ".gitignore",
        "requirements.txt",
    ],
    "Web Projesi (HTML/CSS/JS)": [
        "index.html",
        "css/style.css",
        "js/app.js",
        "assets/images/",
        "README.md",
    ],
    "Veri Analizi Projesi": [
        "data/raw/",
        "data/processed/",
        "notebooks/",
        "scripts/analiz.py",
        "outputs/",
        "README.md",
    ],
}


def sablonlari_yukle():
    if not AYAR_DOSYASI.exists():
        sablonlari_kaydet(VARSAYILAN_SABLONLAR)
        return VARSAYILAN_SABLONLAR.copy()
    try:
        with open(AYAR_DOSYASI, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return VARSAYILAN_SABLONLAR.copy()


def sablonlari_kaydet(sablonlar):
    with open(AYAR_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(sablonlar, f, ensure_ascii=False, indent=2)


def iskelet_olustur(hedef_dizin, proje_adi, sablon_adi, sablonlar):
    if not proje_adi.strip():
        raise ValueError("Proje adı boş olamaz.")
    if sablon_adi not in sablonlar:
        raise ValueError(f"'{sablon_adi}' adında bir şablon bulunamadı.")

    ana_klasor = Path(hedef_dizin) / proje_adi.strip()
    ana_klasor.mkdir(parents=True, exist_ok=True)

    for oge in sablonlar[sablon_adi]:
        temiz_oge = oge.strip()
        if not temiz_oge:
            continue

        hedef_yol = ana_klasor / temiz_oge
        if temiz_oge.endswith("/"):
            hedef_yol.mkdir(parents=True, exist_ok=True)
        else:
            hedef_yol.parent.mkdir(parents=True, exist_ok=True)
            if not hedef_yol.exists():
                hedef_yol.touch()

    return ana_klasor


def klasoru_ac(yol):
    sistem = platform.system()
    if sistem == "Windows":
        os.startfile(yol)
    elif sistem == "Darwin":
        subprocess.Popen(["open", str(yol)])
    else:
        subprocess.Popen(["xdg-open", str(yol)])


def json_dosyasini_duzenle():
    if not AYAR_DOSYASI.exists():
        sablonlari_kaydet(VARSAYILAN_SABLONLAR)

    sistem = platform.system()
    if sistem == "Windows":
        subprocess.Popen(["notepad.exe", str(AYAR_DOSYASI)])
    elif sistem == "Darwin":
        subprocess.Popen(["open", "-a", "TextEdit", str(AYAR_DOSYASI)])
    else:
        subprocess.Popen(["xdg-open", str(AYAR_DOSYASI)])


def arayuzu_baslat():
    # Windows yüksek çözünürlük (DPI) keskinlik ayarı
    if platform.system() == "Windows":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()

    sablonlar = sablonlari_yukle()

    pencere = tk.Tk()
    pencere.title("Proje İskeleti Oluşturucu")
    pencere.geometry("540x360")
    pencere.resizable(False, False)

    ana_cerceve = ttk.Frame(pencere, padding=20)
    ana_cerceve.pack(fill="both", expand=True)

    # 1. Hedef Klasör Seçimi
    ttk.Label(ana_cerceve, text="Hedef Klasör:").grid(row=0, column=0, sticky="w", pady=5)
    dizin_var = tk.StringVar(value=str(Path.home() / "Desktop"))
    dizin_entry = ttk.Entry(ana_cerceve, textvariable=dizin_var, width=40)
    dizin_entry.grid(row=1, column=0, sticky="ew", padx=(0, 8))

    def klasor_sec():
        secilen = filedialog.askdirectory(initialdir=dizin_var.get())
        if secilen:
            dizin_var.set(secilen)

    ttk.Button(ana_cerceve, text="Gözat...", command=klasor_sec).grid(row=1, column=1)

    # 2. Proje Adı
    ttk.Label(ana_cerceve, text="Yeni Proje Adı:").grid(row=2, column=0, sticky="w", pady=(12, 5))
    proje_adi_var = tk.StringVar()
    ttk.Entry(ana_cerceve, textvariable=proje_adi_var).grid(
        row=3, column=0, columnspan=2, sticky="ew"
    )

    # 3. Şablon Seçimi
    ttk.Label(ana_cerceve, text="Proje Şablonu:").grid(row=4, column=0, sticky="w", pady=(12, 5))
    sablon_var = tk.StringVar(value=list(sablonlar.keys())[0])
    sablon_combo = ttk.Combobox(
        ana_cerceve,
        textvariable=sablon_var,
        values=list(sablonlar.keys()),
        state="readonly",
    )
    sablon_combo.grid(row=5, column=0, columnspan=2, sticky="ew")

    # 4. Arayüz İçi Yeni Şablon Ekleme Penceresi
    def yeni_sablon_penceresi():
        ekle_pencere = tk.Toplevel(pencere)
        ekle_pencere.title("Yeni Şablon Oluştur")
        ekle_pencere.geometry("460x380")
        ekle_pencere.resizable(False, False)
        ekle_pencere.grab_set()

        ic_cerceve = ttk.Frame(ekle_pencere, padding=15)
        ic_cerceve.pack(fill="both", expand=True)

        ttk.Label(ic_cerceve, text="Şablon Adı (Örn: Oyun Projesi):").pack(anchor="w")
        yeni_ad_var = tk.StringVar()
        ttk.Entry(ic_cerceve, textvariable=yeni_ad_var).pack(fill="x", pady=(4, 12))

        ttk.Label(
            ic_cerceve,
            text="Klasör ve Dosyalar (Her satıra bir tane, klasör sonuna / koyun):",
        ).pack(anchor="w")

        icerik_metin = tk.Text(ic_cerceve, height=11, width=48)
        icerik_metin.pack(fill="both", expand=True, pady=(4, 12))
        icerik_metin.insert("1.0", "assets/\nsrc/main.py\ndocs/\nREADME.md")

        def sablonu_kaydet_ve_kapat():
            ad = yeni_ad_var.get().strip()
            satirlar = [
                s.strip()
                for s in icerik_metin.get("1.0", "end").splitlines()
                if s.strip()
            ]
            if not ad:
                messagebox.showwarning("Eksik Bilgi", "Lütfen şablon adı girin.", parent=ekle_pencere)
                return
            if not satirlar:
                messagebox.showwarning("Eksik Bilgi", "En az bir klasör veya dosya yazın.", parent=ekle_pencere)
                return

            sablonlar[ad] = satirlar
            sablonlari_kaydet(sablonlar)
            sablon_combo["values"] = list(sablonlar.keys())
            sablon_var.set(ad)
            ekle_pencere.destroy()
            messagebox.showinfo("Kaydedildi", f"'{ad}' şablonu eklendi ve seçildi.")

        buton_satiri = ttk.Frame(ic_cerceve)
        buton_satiri.pack(fill="x")
        ttk.Button(buton_satiri, text="Kaydet", command=sablonu_kaydet_ve_kapat).pack(side="right")
        ttk.Button(buton_satiri, text="İptal", command=ekle_pencere.destroy).pack(side="right", padx=8)

    # 5. Ana İşlem Butonları
    def olustur_tiklandi():
        try:
            olusan_yol = iskelet_olustur(
                dizin_var.get(),
                proje_adi_var.get(),
                sablon_var.get(),
                sablonlar,
            )
            messagebox.showinfo("Başarılı", f"Proje oluşturuldu:\n{olusan_yol}")
            klasoru_ac(olusan_yol)
        except Exception as hata:
            messagebox.showerror("Hata", str(hata))

    alt_butonlar = ttk.Frame(ana_cerceve)
    alt_butonlar.grid(row=6, column=0, columnspan=2, sticky="ew", pady=(22, 0))

    ttk.Button(alt_butonlar, text="+ Yeni Şablon Ekle", command=yeni_sablon_penceresi).pack(side="left")
    ttk.Button(alt_butonlar, text="JSON Dosyasını Aç", command=json_dosyasini_duzenle).pack(side="left", padx=8)
    ttk.Button(alt_butonlar, text="Projeyi Oluştur", command=olustur_tiklandi).pack(side="right")

    ana_cerceve.columnconfigure(0, weight=1)
    pencere.mainloop()


def main():
    parser = argparse.ArgumentParser(description="Proje klasör ve dosya iskeleti oluşturucu")
    parser.add_argument("--ad", help="Oluşturulacak projenin adı")
    parser.add_argument("--dizin", default=".", help="Projenin oluşturulacağı hedef klasör")
    parser.add_argument("--sablon", default="Python Uygulama İskeleti", help="Kullanılacak şablon adı")
    parser.add_argument("--listele", action="store_true", help="Mevcut şablonları listeler")

    args = parser.parse_args()
    sablonlar = sablonlari_yukle()

    if args.listele:
        for ad in sablonlar:
            print(f"- {ad}")
        return

    if args.ad:
        yol = iskelet_olustur(args.dizin, args.ad, args.sablon, sablonlar)
        print(f"Proje oluşturuldu: {yol}")
    else:
        arayuzu_baslat()


if __name__ == "__main__":
    main()
