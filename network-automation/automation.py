from netmiko import ConnectHandler
from datetime import datetime
import os
import difflib
import copy

from inventory import routers

BACKUP_DIR = "backups"
os.makedirs(BACKUP_DIR, exist_ok=True)

for router in routers:
    name = router["name"]

    print(f"[+] {name} bağlanılıyor...")

    try:
        # Netmiko'ya gönderilecek dict (name çıkarıldı)
        device = copy.deepcopy(router)
        device.pop("name")

        conn = ConnectHandler(**device)
        conn.enable()

        print("[+] running-config alınıyor...")
        running_config = conn.send_command("show running-config")

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup_file = f"{BACKUP_DIR}/{name}_{timestamp}.txt"

        with open(backup_file, "w") as f:
            f.write(running_config)

        print(f"[✓] Backup alındı → {backup_file}")

        conn.disconnect()

        # ---- ÖNCEKİ BACKUP ----
        backups = sorted(
            f for f in os.listdir(BACKUP_DIR)
            if f.startswith(name + "_") and f.endswith(".txt")
        )

        if len(backups) < 2:
            print("[i] Önceki backup yok, diff atlandı\n")
            continue

        prev_backup = f"{BACKUP_DIR}/{backups[-2]}"
        curr_backup = f"{BACKUP_DIR}/{backups[-1]}"

        print("[i] Diff alınıyor...")

        with open(prev_backup) as f1, open(curr_backup) as f2:
            prev_lines = f1.readlines()
            curr_lines = f2.readlines()

        diff = list(difflib.unified_diff(
            prev_lines,
            curr_lines,
            fromfile=prev_backup,
            tofile=curr_backup,
            lineterm=""
        ))

        if diff:
            print("[!] Anlamlı konfigürasyon değişikliği:\n")
            for line in diff:
                print(line)

            diff_file = f"{BACKUP_DIR}/{name}_latest.diff"
            with open(diff_file, "w") as f:
                f.write("\n".join(diff))

            print(f"\n[✓] Diff kaydedildi → {diff_file}\n")
        else:
            print("[✓] Konfigürasyon değişmemiş\n")

    except Exception as e:
        print(f"[X] {name} HATA: {e}\n")
