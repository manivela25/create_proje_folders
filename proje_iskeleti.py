#!/usr/bin/env python3
import argparse
import json
import os
import platform
import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

# Varsayılan Proje İskeletleri ({proje_adi} etiketi otomatik olarak girilen proje adıyla değişir)
VARSAYILAN_ISKELETLER = {
    "Python Uygulama İskeleti": {
        "klasorler": ["src", "tests", "docs", "data"],
        "dosyalar": {
            "README.md": "# {proje_adi}\n\nProje açıklaması buraya gelecek.\n\n## Kurulum\n```bash\npip install -r requirements.txt\n```\n",
            "requirements.txt": "# Gerekli kütüphaneler\n",
            ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\nvenv/\n.env\n",
            "src/__init__.py": "",
            "src/main.py": '#!/usr/bin/env python3\n\ndef main():\n    print("{proje_adi} başlatıldı!")\n\nif __name__ == "__main__":\n    main()\n',
            "tests/test_main.py": "def test_ornek():\n    assert True\n"
        }
    },
    "Web Sitesi İskeleti (HTML/CSS/JS)": {
        "klasorler": ["css", "js", "assets/images"],
        "dosyalar": {
            "index.html": '<!DOCTYPE html>\n<html lang="tr">\n<head>\n    <meta charset="UTF-8">\n    <meta name="viewport" content="width=device-width, initial-scale=1.0">\n    <title>{proje_adi}</title>\n    <link rel="stylesheet" href="css/style.css">\n</head>\n<body>\n    <h1>{proje_adi}</h1>\n    <script src="js/app.js"></script>\n</body>\n</html>\n',
            "css/style.css": "* {\n    margin: 0;\n    padding: 0;\n    box-sizing: border-box;\n}\n\nbody {\n    font-family: system-ui, sans-serif;\n    padding: 2rem;\n}\n",
            "js/app.js": 'document.addEventListener("DOMContentLoaded", () => {\n    console.log("{proje_adi} hazır!");\n});\n',
            "README.md": "# {proje_adi}\n\nWeb projesi.\n"
        }
    },
    "Standart İş / Doküman Klasörü": {
        "klasorler": ["01_Belgeler", "02_Gorseller", "03_Ciktilar", "04_Arsiv"],
        "dosyalar": {
            "Notlar.txt": "PROJE: {proje_adi}\n====================\n[ ] Yapılacak 1\n[ ] Yapılacak 2\n"
        }
    }
}

AYAR_DOSYASI = Path.home() / ".proje_iskeletleri.json"


def sablonlari_yukle() -> dict:
    """Kullanıcının özel şablon dosyası varsa onu yükler, yoksa varsayılanı oluşturur."""
    if AYAR_DOSYASI.exists():
        try:
            return json.loads(AYAR_DOSYASI.read_text(encoding="utf-8"))
        except Exception:
            pass
    AYAR_DOSYASI.write_text(json.dumps(VARSAYILAN_ISKELETLER, indent=4, ensure_ascii=False), encoding="utf-8")
    return VARSAYILAN_ISKELETLER


def klasoru_ac(yol: Path):
    sistem = platform.system()
    try:
        if sistem == "Windows":
            os.startfile(yol)
        elif sistem == "Darwin":
            subprocess.run(["open", yol])
        else:
            subprocess.run(["xdg-open", yol])
    except Exception:
        pass


def proje_olustur(ana_dizin: str, proje_adi: str, iskelet_adi: str, iskeletler: dict) -> Path:
    proje_adi = proje_adi.strip()
    if not proje_adi:
        raise ValueError("Proje adı boş bırakılamaz.")

    yasakli = set('<>:"/\\|?*')
    if any(c in proje_adi for c in yasakli):
        raise ValueError(f"Proje adında geçersiz karakter var: {yasakli}")

    hedef_proje = Path(ana_dizin.strip()).expanduser() / proje_adi
    if hedef_proje.exists() and any(hedef_proje.iterdir()):
        raise FileExistsError(f"'{proje_adi}' klasörü zaten dolu!")

    sablon = iskeletler.get(iskelet_adi)
    if not sablon:
        raise ValueError("Geçersiz proje şablonu seçildi.")

    # 1. Ana proje klasörünü ve alt klasörleri oluştur
    hedef_proje.mkdir(parents=True, exist_ok=True)
    for alt_klasor in sablon.get("klasorler", []):
        (hedef_proje / alt_klasor).mkdir(parents=True, exist_ok=True)

    # 2. Şablondaki tüm dosyaları oluştur ve {proje_adi} etiketini doldur
    for dosya_yolu, icerik in sablon.get("dosyalar", {}).items():
        tam_dosya_yolu = hedef_proje / dosya_yolu
        tam_dosya_yolu.parent.mkdir(parents=True, exist_ok=True)
        islenmis_icerik = icerik.replace("{proje_adi}", proje_adi)
        tam_dosya_yolu.write_text(islenmis_icerik, encoding="utf-8")

    return hedef_proje.resolve()


# ==========================================
# GRAFİK ARAYÜZ (GUI)
# ==========================================
class ProjeOlusturucuGUI:
    def __init__(self, root, iskeletler):
        self.root = root
        self.iskeletler = iskeletler
        self.root.title("Proje İskeleti Oluşturucu")
        self.root.geometry("540x430")
        self.root.resizable(False, False)

        ana_cerceve = ttk.Frame(root, padding="20")
        ana_cerceve.pack(fill=tk.BOTH, expand=True)

        # Ana Dizin Seçimi
        ttk.Label(ana_cerceve, text="Projelerin Bulunduğu Ana Klasör:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        dizin_cerceve = ttk.Frame(ana_cerceve)
        dizin_cerceve.pack(fill=tk.X, pady=(5, 12))

        self.dizin_var = tk.StringVar(value=str(Path.home() / "Desktop"))
        ttk.Entry(dizin_cerceve, textvariable=self.dizin_var).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        ttk.Button(dizin_cerceve, text="Gözat...", command=self.dizin_sec).pack(side=tk.RIGHT)

        # Proje Adı
        ttk.Label(ana_cerceve, text="Yeni Proje Adı:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.proje_var = tk.StringVar(value="YeniProjem")
        ttk.Entry(ana_cerceve, textvariable=self.proje_var).pack(fill=tk.X, pady=(5, 12))

        # İskelet Seçimi
        ttk.Label(ana_cerceve, text="Proje Tipi / İskeleti:", font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.iskelet_var = tk.StringVar(value=list(self.iskeletler.keys())[0])
        secici = ttk.Combobox(ana_cerceve, textvariable=self.iskelet_var, values=list(self.iskeletler.keys()),
                              state="readonly")
        secici.pack(fill=tk.X, pady=(5, 10))
        secici.bind("<<ComboboxSelected>>", self.onizleme_guncelle)

        # Önizleme Alanı
        ttk.Label(ana_cerceve, text="Oluşturulacak Yapı Önizlemesi:", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.onizleme_text = tk.Text(ana_cerceve, height=7, font=("Consolas", 9), state="disabled", bg="#f4f4f4")
        self.onizleme_text.pack(fill=tk.X, pady=(4, 10))
        self.onizleme_guncelle()

        # Alt Butonlar
        alt_cerceve = ttk.Frame(ana_cerceve)
        alt_cerceve.pack(fill=tk.X, pady=(5, 0))

        self.ac_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(alt_cerceve, text="Oluşturunca klasörü aç", variable=self.ac_var).pack(side=tk.LEFT)
        ttk.Button(alt_cerceve, text="Şablonları Düzenle (JSON)", command=self.sablon_dosyasini_ac).pack(side=tk.RIGHT)

        ttk.Button(ana_cerceve, text="Projeyi Oluştur", command=self.olustur_tiklandi).pack(fill=tk.X, ipady=6,
                                                                                            pady=(12, 0))

    def dizin_sec(self):
        secilen = filedialog.askdirectory(initialdir=self.dizin_var.get())
        if secilen:
            self.dizin_var.set(secilen)

    def sablon_dosyasini_ac(self):
        messagebox.showinfo("Bilgi",
                            f"Açılacak JSON dosyasından kendi klasör ve dosya yapılarınızı ekleyip kaydedebilirsiniz.\n\nKonum: {AYAR_DOSYASI}")
        klasoru_ac(AYAR_DOSYASI)

    def onizleme_guncelle(self, event=None):
        secilen = self.iskeletler.get(self.iskelet_var.get(), {})
        satirlar = ["📁 Klasörler:"] + [f"   └── {k}/" for k in secilen.get("klasorler", [])]
        satirlar += ["📄 Dosyalar:"] + [f"   └── {d}" for d in secilen.get("dosyalar", {}).keys()]

        self.onizleme_text.config(state="normal")
        self.onizleme_text.delete("1.0", tk.END)
        self.onizleme_text.insert("1.0", "\n".join(satirlar))
        self.onizleme_text.config(state="disabled")

    def olustur_tiklandi(self):
        try:
            yol = proje_olustur(self.dizin_var.get(), self.proje_var.get(), self.iskelet_var.get(), self.iskeletler)
            messagebox.showinfo("Başarılı", f"Proje iskeleti oluşturuldu:\n{yol}")
            if self.ac_var.get():
                klasoru_ac(yol)
        except Exception as e:
            messagebox.showerror("Hata", str(e))


# ==========================================
# BAŞLATICI (CLI & GUI)
# ==========================================
if __name__ == "__main__":
    iskeletler = sablonlari_yukle()

    parser = argparse.ArgumentParser(description="Tek komutla tam proje iskeleti oluşturucu.")
    parser.add_argument("-d", "--dizin", default=str(Path.home() / "Desktop"),
                        help="Projelerin oluşturulacağı ana dizin")
    parser.add_argument("-p", "--proje", help="Yeni projenin adı")
    parser.add_argument("-t", "--tip", default=list(iskeletler.keys())[0], help="Kullanılacak proje şablonu adı")

    args = parser.parse_args()

    if args.proje:
        try:
            sonuc = proje_olustur(args.dizin, args.proje, args.tip, iskeletler)
            print(f"[BAŞARILI] Proje oluşturuldu: {sonuc}")
        except Exception as e:
            print(f"[HATA] {e}")
            sys.exit(1)
    else:
        root = tk.Tk()
        app = ProjeOlusturucuGUI(root, iskeletler)
        root.mainloop()
