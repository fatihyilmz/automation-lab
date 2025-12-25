from netmiko import ConnectHandler
from datetime import datetime
from inventory import routers

for router in routers:
    try:
        name = router["name"]
        print(f"[+] {name} bağlanılıyor...")

        # name alanını Netmiko'ya göndermiyoruz
        netmiko_router = router.copy()
        netmiko_router.pop("name")

        conn = ConnectHandler(**netmiko_router)
        conn.enable()

        config = conn.send_command("show running-config")

        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        filename = f"backups/{name}_{timestamp}.txt"

        with open(filename, "w") as f:
            f.write(config)

        conn.disconnect()
        print(f"[✓] {name} backup alındı → {filename}")

    except Exception as e:
        print(f"[!] {router.get('name','UNKNOWN')} HATA: {e}")
