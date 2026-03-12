from flask import Flask, render_template, request, jsonify
import os
import re
import requests
import random

app = Flask(__name__)

# Ruta absoluta al catàleg
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_TXT = os.path.join(BASE_DIR, "dades/musica/cataleg_musical.txt")

def carregar_cataleg():
    cataleg = []
    if not os.path.exists(RUTA_TXT):
        print(f"Error: No s'ha trobat el fitxer a {RUTA_TXT}")
        return []
    try:
        with open(RUTA_TXT, "r", encoding="utf-8") as f:
            contingut = f.read()
            blocs = contingut.split("---------------------------------------------")
            for bloc in blocs:
                bloc = bloc.strip()
                if not bloc or "[" not in bloc: continue
                
                match_nom = re.search(r"\[\s*(\d+)\]\s*(.*)", bloc)
                match_params = re.search(r"Freq:\s*([\d.]+)\s*\|\s*Amp:\s*(\d+)", bloc)
                match_url = re.search(r"URL:\s*(http\S+)", bloc)
                match_art = re.search(r"ART:\s*(http\S+)", bloc)
                
                if match_nom and match_params:
                    id_song = int(match_nom.group(1))
                    nom_complet = match_nom.group(2).strip()
                    artwork = match_art.group(1) if (match_art and match_art.group(1)) else "https://images.unsplash.com/photo-1470225620780-dba8ba36b745?w=400&h=400&fit=crop"
                    
                    cataleg.append({
                        "id": id_song,
                        "nom": nom_complet,
                        "freq": float(match_params.group(1)),
                        "amp": int(match_params.group(2)),
                        "url": match_url.group(1) if match_url else None,
                        "art": artwork
                    })
        return sorted(cataleg, key=lambda x: x['id'], reverse=True)
    except Exception as e:
        print(f"Error llegint catàleg: {e}")
        return []

def guarda_cataleg(c_list):
    try:
        # Sort by ID to maintain order
        c_list.sort(key=lambda x: x['id'])
        with open(RUTA_TXT, "w", encoding="utf-8") as f:
            f.write("=" * 30 + " CATÀLEG " + "=" * 30 + "\n\n")
            for c in c_list:
                f.write(f"[{c['id']:3}] {c['nom']}\n")
                f.write(f"      Freq: {c['freq']} | Amp: {c['amp']}\n")
                if c.get("url"): f.write(f"      URL: {c['url']}\n")
                if c.get("art"): f.write(f"      ART: {c['art']}\n")
                f.write("-" * 45 + "\n")
    except Exception as e:
        print(f"Error guardant catàleg: {e}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/songs')
def get_songs():
    return jsonify(carregar_cataleg())

@app.route('/api/lyrics')
def get_lyrics():
    artist = request.args.get('artist')
    title = request.args.get('title')
    if not artist or not title:
        return jsonify({"lyrics": "Falten paràmetres (artist, title)"}), 400
    
    try:
        url = f"https://api.lyrics.ovh/v1/{artist}/{title}"
        res = requests.get(url, timeout=5).json()
        return jsonify({"lyrics": res.get("lyrics", "No s'han trobat lletres per aquesta cançó.")})
    except Exception as e:
        return jsonify({"lyrics": "Error connectant amb el servidor de lletres."})

@app.route('/api/add_song', methods=['POST'])
def add_song_manual():
    data = request.get_json()
    nom = data.get('nom')
    artist = data.get('artist')
    url = data.get('url')
    art = data.get('art')
    
    if not nom or not artist:
        return jsonify({"status": "error", "message": "Nom i artista obligatoris"}), 400
    
    cataleg = carregar_cataleg()
    proper_idx = max([c['id'] for c in cataleg]) + 1 if cataleg else 1
    
    nova = {
        "id": proper_idx,
        "nom": f"{nom} - {artist}",
        "freq": round(random.uniform(0.6, 1.6), 2),
        "amp": random.randint(20, 40),
        "url": url,
        "art": art if art else "https://images.unsplash.com/photo-1470225620780-dba8ba36b745?w=400&h=400&fit=crop"
    }
    
    cataleg.append(nova)
    guarda_cataleg(cataleg)
    return jsonify({"status": "ok", "song": nova})

@app.route('/api/search', methods=['POST'])
def search_songs():
    query = request.get_json().get('query', '')
    if not query: return jsonify({"status": "error", "message": "Query buida"})
    
    itunes_url = f"https://itunes.apple.com/search?term={query}&entity=song&limit=12"
    try:
        res = requests.get(itunes_url, timeout=10).json()
        results = res.get("results", [])
        cataleg = carregar_cataleg()
        proper_idx = max([c['id'] for c in cataleg]) + 1 if cataleg else 1
        
        nous = 0
        for r in results:
            nom = f"{r['trackName']} - {r['artistName']}"
            if not any(c['nom'] == nom for c in cataleg):
                nova = {
                    "id": proper_idx, "nom": nom, 
                    "freq": round(random.uniform(0.6, 1.6), 2),
                    "amp": random.randint(20, 40), 
                    "url": r.get("previewUrl"),
                    "art": r.get("artworkUrl100").replace("100x100", "400x400")
                }
                cataleg.append(nova)
                proper_idx += 1; nous += 1
        
        if nous > 0: guarda_cataleg(cataleg)
        return jsonify({"status": "ok", "added": nous, "songs": carregar_cataleg()})
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
