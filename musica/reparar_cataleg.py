import os, re, requests, time

RUTA_TXT = "dades/musica/cataleg_musical.txt"

def reparar():
    if not os.path.exists(RUTA_TXT): return
    with open(RUTA_TXT, "r", encoding="utf-8") as f:
        contingut = f.read()
    
    blocs = contingut.split("---------------------------------------------")
    reparats = []
    
    print("🔧 Reparant catàleg (buscant àudio i portades a l'API)...")
    
    for bloc in blocs:
        match_nom = re.search(r"\[\s*(\d+)\]\s*(.*)", bloc)
        if match_nom:
            idx = match_nom.group(1)
            nom_complet = match_nom.group(2).strip()
            
            # Si ja té URL i ART, el deixem tal qual
            if "URL: http" in bloc and "ART: http" in bloc:
                reparats.append(bloc.strip())
                continue
                
            # Si no, busquem a l'API
            try:
                print(f"🔍 Buscant: {nom_complet}...")
                res = requests.get(f"https://itunes.apple.com/search?term={nom_complet}&limit=1").json()
                if res['results']:
                    r = res['results'][0]
                    url = r.get("previewUrl", "")
                    art = r.get("artworkUrl100", "").replace("100x100", "400x400")
                    freq = re.search(r"Freq:\s*([\d.]+)", bloc).group(1)
                    amp = re.search(r"Amp:\s*(\d+)", bloc).group(1)
                    
                    nou_bloc = f"[{idx:>3}] {nom_complet}\n      Freq: {freq} | Amp: {amp}\n      URL: {url}\n      ART: {art}"
                    reparats.append(nou_bloc)
                else:
                    reparats.append(bloc.strip())
                time.sleep(0.2) # Evitar bloqueig de l'API
            except:
                reparats.append(bloc.strip())

    with open(RUTA_TXT, "w", encoding="utf-8") as f:
        f.write("=" * 30 + " CATÀLEG REPARAT " + "=" * 30 + "\n\n")
        f.write("\n---------------------------------------------\n".join(reparats))
        f.write("\n---------------------------------------------\n")

if __name__ == "__main__":
    reparar()
