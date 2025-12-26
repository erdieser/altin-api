from fastapi import FastAPI
import requests
from bs4 import BeautifulSoup

app = FastAPI()

def verileri_bigparadan_cek():
    url = "https://bigpara.hurriyet.com.tr/altin/"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(url, headers=headers)
        if response.status_code != 200:
            return False, []

        soup = BeautifulSoup(response.content, "html.parser")
        satirlar = soup.find_all("ul")
        
        sonuc_listesi = []
        
        map_listesi = {
            "ALTIN (TL/GR)": "Gram Altin",
            "22 Ayar Bilezik": "22 Ayar Bilezik",
            "Cumhuriyet Altını": "Cumhuriyet Altini",
            "Yarım Altın": "Yarim Altin",
            "Çeyrek Altın": "Ceyrek Altin",
            "Reşat Altını": "Resat Altini",
            "22 Ayar Altın TL/Gr": "22 Ayar Gram",
            "14 Ayar Altın TL/Gr": "14 Ayar Gram",
            "Ata Altın": "Ata Altin"
        }
        
        eklenenler = []

        for satir in satirlar:
            metin = satir.get_text()
            
            for site_adi, api_adi in map_listesi.items():
                if site_adi in metin and api_adi not in eklenenler:
                    hucreler = satir.find_all("li")
                    
                    if len(hucreler) >= 4:
                        alis = hucreler[2].get_text(strip=True)
                        satis = hucreler[3].get_text(strip=True)
                        
                        # Alış fiyatı sayı içeriyorsa veriyi alıyoruz
                        if any(c.isdigit() for c in alis):
                            # SADECE İSİM VE SATIŞ FİYATI
                            veri_objesi = {
                                "name": api_adi,
                                "selling": alis
                            }
                            
                            sonuc_listesi.append(veri_objesi)
                            eklenenler.append(api_adi)
                            break
                            
        return True, sonuc_listesi

    except Exception as e:
        print(f"Hata: {e}")
        return False, []

@app.get("/economy/goldPrice")
def get_gold_price():
    basari, veriler = verileri_bigparadan_cek()
    return {
        "success": basari,
        "result": veriler
    }

@app.get("/")
def home():
    return {"message": "API Aktif."}