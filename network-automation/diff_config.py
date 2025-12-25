import difflib
import glob
import os

ROUTER_NAME = "R1"
BACKUP_DIR = "backups"

# R1'e ait tüm backup dosyalarını bul
files = sorted(
    glob.glob(f"{BACKUP_DIR}/{ROUTER_NAME}_*.txt"),
    key=os.path.getmtime
)

if len(files) < 2:
    print("[!] Karşılaştırmak için en az 2 backup gerekir")
    exit()

old_file = files[-2]
new_file = files[-1]

print(f"[i] Karşılaştırılıyor:")
print(f"    Eski: {old_file}")
print(f"    Yeni: {new_file}\n")

with open(old_file) as f1, open(new_file) as f2:
    old_lines = f1.readlines()
    new_lines = f2.readlines()

diff = difflib.unified_diff(
    old_lines,
    new_lines,
    fromfile=old_file,
    tofile=new_file,
    lineterm=""
)

changes = list(diff)

if not changes:
    print("[✓] Konfigürasyon değişmemiş")
else:
    print("[!] Konfigürasyon farkları bulundu:\n")
    diff_file = f"backups/{ROUTER_NAME}_diff.txt"

    with open(diff_file, "w") as f:
        for line in changes:
            f.write(line + "\n")
            print(line)

    print(f"\n[✓] Diff dosyaya yazıldı → {diff_file}")
