"""Tests of the Turkish reading of numbers and units: python VL_cekirdek.py test"""
import os

os.environ["DERS_DIL"] = "tr-TR"

from VL_cekirdek import okunus, tr_sayi, okunus_uyarilari

DURUMLAR = [
    ("1,12 eV", "bir virgül on iki elektronvolt"),
    ("0,05 A", "sıfır virgül sıfır beş amper"),
    ("0.005 A", "sıfır virgül sıfır sıfır beş amper"),
    ("0.125", "sıfır virgül yüz yirmi beş"),
    ("3.14", "üç virgül on dört"),
    ("2,30 V", "iki virgül otuz volt"),
    ("4,7 µF", "dört virgül yedi mikrofarad"),
    ("4,7 μF", "dört virgül yedi mikrofarad"),
    ("10.000 Ω", "on bin ohm"),
    ("1.000.000", "bir milyon"),
    ("1500 Hz", "bin beş yüz hertz"),
    ("−5 V", "eksi beş volt"),
    ("-5 V", "eksi beş volt"),
    ("5 - 3", "beş eksi üç"),
    ("5–10 kΩ", "beş ile on kiloohm"),
    ("5-10 kΩ", "beş ile on kiloohm"),
    ("%15", "yüzde on beş"),
    ("15 %", "yüzde on beş"),
    ("1,5·10^16 cm^-3", "bir virgül beş çarpı on üzeri on altı bölü santimetre küp"),
    ("10⁻³ s", "on üzeri eksi üç saniye"),
    ("10^-3 s", "on üzeri eksi üç saniye"),
    ("1/2", "bir bölü iki"),
    ("90°", "doksan derece"),
    ("25 °C", "yirmi beş santigrat derece"),
    ("314 rad/s", "üç yüz on dört radyan bölü saniye"),
    ("5 kV/m", "beş kilovolt bölü metre"),
    ("2 mT", "iki militesla"),
    ("3 µC", "üç mikrokulon"),
    ("50 Hz", "elli hertz"),
    ("2,5 kHz", "iki virgül beş kilohertz"),
    ("100 mA", "yüz miliamper"),
    ("12 V ve 3 A", "on iki volt ve üç amper"),
    ("R1 = 4,7 kΩ", "R bir = dört virgül yedi kiloohm"),
    ("1,05", "bir virgül sıfır beş"),
    ("2026", "iki bin yirmi altı"),
    ("0 V", "sıfır volt"),
    ("$U = 5 V$", "U = beş volt"),
    ("Kapitel 7", "Kapitel yedi"),
    ("IGBT", "i ge be te"),
    ("21 kWh", "yirmi bir kilovatsaat"),
]

TR_SAYI = [((0.005, 3), "0,005"), ((1.12, 2), "1,12"), ((2.30, 2), "2,3"), ((-5.0, 1), "−5"), ((1250.5, 1), "1250,5")]


def main() -> int:
    hata = 0
    for girdi, bek in DURUMLAR:
        cik = okunus(girdi)
        if cik != bek:
            hata += 1
            print(f"ERROR  {girdi!r}\n      expected: {bek!r}\n      actual:   {cik!r}")
        if okunus(cik) != cik:
            hata += 1
            print(f"ERROR (changed when applied twice) {girdi!r}: {okunus(cik)!r}")
    for (x, n), bek in TR_SAYI:
        if tr_sayi(x, n) != bek:
            hata += 1
            print(f"ERROR tr_sayi{(x, n)} = {tr_sayi(x, n)!r}, expected {bek!r}")
    if okunus_uyarilari("akım 1.250 A") != ["1.250"] or okunus_uyarilari("10.000 Ω ve 0.005") != ["10.000"]:
        hata += 1
        print("ERROR okunus_uyarilari", okunus_uyarilari("akım 1.250 A"), okunus_uyarilari("10.000 Ω ve 0.005"))
    toplam = len(DURUMLAR) * 2 + len(TR_SAYI) + 1
    print(f"{toplam - hata}/{toplam} tests passed")
    return 1 if hata else 0


if __name__ == "__main__":
    raise SystemExit(main())
