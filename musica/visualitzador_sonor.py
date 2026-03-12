import math
import time
import random
import os
import re
import requests
import wave
import struct
import subprocess
import webbrowser

# ... (rest of imports and constants)

# RUTES DE CONFIGURACIÓ
RUTA_TXT = "dades/musica/cataleg_musical.txt"
RUTA_TEMP_AUDIO = "dades/musica/temp_audio.m4a"
RUTA_TEMP_WAV = "dades/musica/temp_audio.wav"
SIMBOL_UNIFORME = "█"

def neteja_pantalla():
    os.system('cls' if os.name == 'nt' else 'clear')

def carregar_cataleg_des_de_txt():
    cataleg = {}
    if not os.path.exists(RUTA_TXT): return {}
    try:
        with open(RUTA_TXT, "r", encoding="utf-8") as f:
            contingut = f.read()
            blocs = contingut.split("---------------------------------------------")
            for bloc in blocs:
                match_nom = re.search(r"\[\s*(\d+)\]\s*(.*)", bloc)
                match_params = re.search(r"Freq:\s*([\d.]+)\s*\|\s*Amp:\s*(\d+)", bloc)
                match_url = re.search(r"URL:\s*(http\S+)", bloc)
                
                if match_nom and match_params:
                    idx = int(match_nom.group(1))
                    cataleg[idx] = {
                        "nom": match_nom.group(2).strip(),
                        "freq": float(match_params.group(1)),
                        "amp": int(match_params.group(2)),
                        "url": match_url.group(1) if match_url else None,
                        "soroll": 8,
                        "caracter": SIMBOL_UNIFORME
                    }
        return cataleg
    except: return {}

def guarda_cataleg_a_fitxer(cataleg):
    try:
        with open(RUTA_TXT, "w", encoding="utf-8") as f:
            f.write("=" * 70 + "\n")
            f.write("      🎧 CATÀLEG MUSICAL AMB PREVISUALITZACIONS REALS 🎧      \n")
            f.write("=" * 70 + "\n\n")
            for i in sorted(cataleg.keys()):
                c = cataleg[i]
                f.write(f"[{i:3}] {c['nom']}\n")
                f.write(f"      Freq: {c['freq']} | Amp: {c['amp']}\n")
                if c.get("url"): f.write(f"      URL: {c['url']}\n")
                f.write("-" * 45 + "\n")
    except: pass

def descarrega_audio(url):
    """Descarrega el fragment de la cançó real."""
    try:
        resposta = requests.get(url, timeout=10)
        if resposta.status_code == 200:
            with open(RUTA_TEMP_AUDIO, "wb") as f:
                f.write(resposta.content)
            return True
    except: pass
    return False

def genera_audio_sintetic(freq_base, durada=5):
    """Sintetitzador de reserva si no hi ha MP3."""
    sample_rate = 44100.0
    audio_freq = 220 + (freq_base * 330)
    try:
        with wave.open(RUTA_TEMP_WAV, 'w') as wav:
            wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(sample_rate)
            for i in range(int(sample_rate * durada)):
                val = int(32767.0 * math.sin(2.0 * math.pi * audio_freq * i / sample_rate))
                wav.writeframesraw(struct.pack('<h', val))
        return True
    except: return False

def reprodueix_audio_real():
    """Tenta reproduir el fitxer MP3/M4A descarregat."""
    # Llista de reproductors comuns de terminal
    reproductors = [
        ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet", RUTA_TEMP_AUDIO],
        ["mpv", "--no-video", RUTA_TEMP_AUDIO],
        ["cvlc", "--play-and-exit", "--intf", "dummy", RUTA_TEMP_AUDIO],
        ["mpg123", "-q", RUTA_TEMP_AUDIO]
    ]
    for cmd in reproductors:
        try:
            return subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except FileNotFoundError: continue
    return None

def reprodueix_audio_sintetic():
    try:
        cmd = "aplay" if os.name != 'nt' else "powershell"
        if cmd == "aplay":
            return subprocess.Popen(["aplay", "-q", RUTA_TEMP_WAV], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except: pass
    return None

def visualitza_onda(canço):
    neteja_pantalla()
    print(f"\n🎧 PREPARANT: {canço['nom'].upper()}")
    
    proces_audio = None
    es_real = False
    
    if canço.get("url"):
        print("🌍 Descarregant previsualització real...")
        if descarrega_audio(canço["url"]):
            proces_audio = reprodueix_audio_real()
            es_real = True if proces_audio else False
            
    if not es_real:
        print("🎹 Generant so sintètic (reproductor real no trobat)...")
        genera_audio_sintetic(canço["freq"])
        proces_audio = reprodueix_audio_sintetic()

    print(f"\n🎧 REPRODUINT: {canço['nom'].upper()}")
    print("=" * 60)
    
    durada = 150 if es_real else 70 # Les reals solen durar 30s
    for t in range(durada):
        base = abs(math.sin(t * canço['freq']) * canço['amp'])
        intensitat = int(base + random.uniform(0, 8))
        
        color = "\033[92m"
        if intensitat > 25: color = "\033[91m"
        elif intensitat > 15: color = "\033[93m"
            
        print(f"{color}{SIMBOL_UNIFORME * intensitat}\033[0m")
        time.sleep(0.15 if es_real else 0.08)
    
    if proces_audio: proces_audio.terminate()
    input("\nPremeu ENTER per tornar...")

def importar_des_de_api(cataleg):
    cerca = input("\n🔍 Quina cançó o artista vols cercar?: ")
    print(f"🌍 Connectant amb l'API d'iTunes...")
    try:
        url = f"https://itunes.apple.com/search?term={cerca}&entity=song&limit=10"
        res = requests.get(url, timeout=10).json()
        resultats = res.get("results", [])
        
        proper_idx = max(cataleg.keys()) + 1 if cataleg else 1
        nous = 0
        for r in resultats:
            nom = f"{r['trackName']} - {r['artistName']}"
            if not any(c["nom"] == nom for c in cataleg.values()):
                cataleg[proper_idx] = {
                    "nom": nom, "freq": round(random.uniform(0.6, 1.6), 2),
                    "amp": random.randint(15, 25), "url": r.get("previewUrl")
                }
                proper_idx += 1; nous += 1
        
        if nous > 0:
            guarda_cataleg_a_fitxer(cataleg)
            print(f"✅ S'han afegit {nous} cançons amb àudio real al catàleg!")
        else: print("ℹ️ No s'ha trobat res nou.")
    except: print("❌ Error de connexió a l'API.")
    time.sleep(2)

def mostrar_menu():
    if not os.path.exists("dades/musica"): os.makedirs("dades/musica")
    cataleg = carregar_cataleg_des_de_txt()
    
    while True:
        neteja_pantalla()
        print("╔════════════════════════════════════════════════════════╗")
        print("║          🎵 VISUALITZADOR MUSICAL REAL v3.0 🎵         ║")
        print("╚════════════════════════════════════════════════════════╝")
        print(f"Catàleg: {len(cataleg)} cançons")
        print("\nOPCIONS: [NUM] Escolta | [A] Importa de l'API | [Q] Surt")
        
        op = input("\nAcció > ").strip().lower()
        if op == 'q': break
        elif op == 'a': importar_des_de_api(cataleg)
        else:
            try:
                num = int(op)
                if num in cataleg: visualitza_onda(cataleg[num])
            except: pass

if __name__ == "__main__":
    # 1. Aixecar el servidor Flask en segon pla (Port 5000)
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../"))
    port = 5000
    
    print(f"🌐 Iniciant servidor Flask a: http://localhost:{port}")
    
    try:
        # Iniciem Flask en segon pla
        subprocess.Popen(
            ["python3", "app.py"],
            cwd=root_dir,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        
        # 2. Generar la URL per Codespaces
        # El format de Codespaces és: https://USUARI-REPO-PORT.github.dev/
        print("\n" + "="*60)
        print(f"🚀 APP EN FLASK LISTA!")
        print(f"🔗 Obre aquest enllaç: http://localhost:{port}")
        print("💡 Si estàs a Codespaces, VS Code obrirà el port automàticament.")
        print("="*60 + "\n")
        
        # Intentem obrir automàticament
        time.sleep(2)
        webbrowser.open(f"http://localhost:{port}")
    except Exception as e:
        print(f"⚠️ Error iniciant Flask: {e}")
    
    mostrar_menu()
