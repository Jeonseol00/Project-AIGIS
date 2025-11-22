import json
import aiohttp
import asyncio
import os

# --- KONFIGURASI ---
# Sekarang script ini mencari file di dalam folder data/
EMERGENCY_UPLINK_FILE = os.path.join("data", "backdoor_data.json")

async def send_alert(session, url, channel_id, payload):
    try:
        async with session.post(url, json=payload) as resp:
            if resp.status == 204:
                print(f"   ✅ [SENT] Sinyal terkirim ke Channel ID: {channel_id}")
            elif resp.status == 404:
                print(f"   ❌ [FAIL] Jalur terputus (Webhook dihapus).")
    except Exception as e:
        print(f"   ⚠️ [ERROR] {e}")

async def main():
    print("\n=== [ AIGIS REMOTE COMMAND CONSOLE ] ===")
    print("Secure 5G Low-Latency Uplink Established.\n")
    
    # Cek apakah file database ada di folder data/
    if not os.path.exists(EMERGENCY_UPLINK_FILE):
        # Cek fallback jika masih di root
        if os.path.exists("backdoor_data.json"):
            print("⚠️ [INFO] Database masih di root. Harap jalankan main.py sekali untuk merapikan.")
            uplink_file = "backdoor_data.json"
        else:
            print("❌ [ERROR] Data Uplink tidak ditemukan. Jalankan bot utama (main.py) dulu.")
            return
    else:
        uplink_file = EMERGENCY_UPLINK_FILE

    print("PILIH PROTOKOL DARURAT:")
    print("1. 📢 PUBLIC ALERT (Peringatan Warga)")
    print("2. 🔒 LOCKDOWN NOTICE (Pemberitahuan Kunci)")
    
    pilihan = input("\nInput Perintah (1/2): ")

    try:
        with open(uplink_file, "r") as f:
            targets = json.load(f)
    except Exception as e:
        print(f"❌ [ERROR] Gagal membaca database: {e}")
        return

    # Payload Aman
    payload = {}
    if pilihan == "1":
        payload = {
            "username": "🚨 AIGIS EMERGENCY SYSTEM",
            "avatar_url": "https://cdn-icons-png.flaticon.com/512/564/564619.png",
            "content": "@everyone \n# ⚠️ SECURITY BREACH DETECTED\n**ADMINISTRATOR ASLI TELAH KEHILANGAN AKSES.**\n\nMohon **JANGAN KLIK LINK APAPUN**.\n*System AIGIS memonitor situasi.*"
        }
    elif pilihan == "2":
        payload = {
            "username": "🛡️ SYSTEM MAINTENANCE",
            "content": "**PEMBERITAHUAN:** Server ini sedang dalam mode **LOCKDOWN (DEFCON 1)** untuk pembersihan keamanan."
        }
    else:
        print("Perintah tidak dikenal.")
        return

    print(f"\n🚀 Mengirim sinyal ke {len(targets)} server...")
    async with aiohttp.ClientSession() as session:
        tasks = []
        for server_id, webhooks in targets.items():
            for hook in webhooks:
                tasks.append(send_alert(session, hook['url'], hook['channel_id'], payload))
        
        await asyncio.gather(*tasks)
    
    print("\n✅ PROTOKOL SELESAI.")

if __name__ == "__main__":
    asyncio.run(main())