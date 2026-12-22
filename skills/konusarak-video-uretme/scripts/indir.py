"""Downloads the files that are not part of this repository: matter.js and four logos. Run once before kur.py.

Usage: python -B indir.py
Source: cdn.jsdelivr.net (npm packages matter-js 0.20.0 and @lobehub/icons-static-svg 1.107.0, both MIT).
Every file is compared with a fixed SHA-256 value and is not saved if it differs.
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

ASSETS = Path(__file__).resolve().parent / "sablon" / "assets"
CDN = "https://cdn.jsdelivr.net/npm/"
IKON = CDN + "@lobehub/icons-static-svg@1.107.0/"
# file under sablon/assets: (address, SHA-256)
DOSYALAR = {
    "matter.min.js": (CDN + "matter-js@0.20.0/build/matter.min.js", "72d30be0f579eb02ce1e0b6f9d359a4f392e6837e5a26ba8be5dbee7f88e24ae"),
    "logolar/openai.svg": (IKON + "icons/openai.svg", "a595df6b423920c67a7f8f73c063e4bfb72d415948097b6cac063a2366bb5186"),
    "logolar/deepseek.svg": (IKON + "icons/deepseek.svg", "8f9443e351b6dacce71871790201b799d92e8bf96a45ef79aeb5e9bf4db423e2"),
    "logolar/claude-renkli.svg": (IKON + "icons/claude-color.svg", "a3101f3047a119aa11825ad9369510f0c472428c8c52d420e31bc62db44a8364"),
    "logolar/gemini-renkli.svg": (IKON + "icons/gemini-color.svg", "8ab0a9bafec11f7e69bcb9fc4ffd8f1bc927d1ddcbbb6ff36dee5ae8b5a9d602"),
}


def main():
    hata = 0
    for ad, (adres, ozet) in DOSYALAR.items():
        hedef = ASSETS / ad
        if hedef.exists() and hashlib.sha256(hedef.read_bytes()).hexdigest() == ozet:
            print("already there:", ad)
            continue
        try:
            istek = urllib.request.Request(adres, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(istek, timeout=60) as r:
                veri = r.read()
        except OSError as e:
            print(f"FAILED: {ad}: {e}")
            hata = 1
            continue
        if hashlib.sha256(veri).hexdigest() != ozet:
            print(f"FAILED: {ad}: checksum differs, not saved")
            hata = 1
            continue
        hedef.parent.mkdir(parents=True, exist_ok=True)
        hedef.write_bytes(veri)
        print("downloaded:", ad)
    return hata


if __name__ == "__main__":
    sys.exit(main())
