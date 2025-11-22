import google.generativeai as genai
import asyncio

# --- TEMPEL API KEY BARU KAMU DI SINI ---
PLACEHOLDER_KEY = "MASUKKAN_API_KEY_DISINI"
TEST_KEY = "MASUKKAN_API_KEY_DISINI" # <-- GANTI INI

async def run_test():
    if TEST_KEY == PLACEHOLDER_KEY or not TEST_KEY:
        print("❌ ERROR: Harap tempelkan API Key-mu di dalam script 'test_key.py'.")
        return

    print("🔄 Menghubungi Google AI (v1)...")
    
    try:
        genai.configure(api_key=TEST_KEY)
        
        print("\n[INFO] Mencari model yang tersedia di akunmu...")
        available_models = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                available_models.append(m.name)
                print(f"  -> Ditemukan: {m.name}") # Tampilkan semua model yang tersedia

        # Pilih model terbaik yang ADA di daftarmu
        model_name = None
        if 'models/gemini-2.5-pro' in available_models:
            model_name = 'models/gemini-2.5-pro'
        elif 'models/gemini-2.5-flash' in available_models:
            model_name = 'models/gemini-2.5-flash'
        else:
            model_name = 'gemini-pro' # Fallback terakhir jika model baru tidak ada

        if not model_name:
             print("\n[ERROR] Tidak ada model yang cocok ditemukan di akunmu.")
             return

        print(f"\n[INFO] Mengetes koneksi ke model: {model_name}...")
        model = genai.GenerativeModel(model_name)
        response = await model.generate_content_async("Tes koneksi. Jawab 'OK' jika berhasil.")
        
        print("\n✅ KONEKSI BERHASIL!")
        print(f"Respon AI: {response.text}")
        print("\nLibrary sudah update dan API Key VALID. Bot akan berfungsi.")

    except Exception as e:
        print("\n❌ KONEKSI GAGAL!")
        print("Penyebab Error:")
        print(e)
        print("\nSARAN: Pastikan API Key sudah benar dan tidak ada spasi. Jika masih gagal, buat API Key baru di Google AI Studio.")

if __name__ == "__main__":
    asyncio.run(run_test())