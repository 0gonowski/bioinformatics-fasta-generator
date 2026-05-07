# s30688_2026.py
# Numer albumu: s30688
# Data: 2026-05-07
# Generator losowych sekwencji DNA w formacie FASTA.
# Dodatkowe funkcje: batch mode, konfigurowalny rozklad,
# wyszukiwanie motywow, nic komplementarna/odwrotnie komplementarna.

import random
import os


def generate_sequence(length: int) -> str:
    """Zwraca losową sekwencję DNA o zadanej długości."""
    # Losujemy kazdy nukleotyd niezaleznie z rownym prawdopodobienstwem
    return "".join(random.choice("ACGT") for _ in range(length))


def generate_sequence_weighted(length: int, weights: dict) -> str:
    """Zwraca losową sekwencję DNA z konfigurowalnym rozkladem.
    weights - slownik np. {'A': 30, 'C': 20, 'G': 20, 'T': 30}."""
    nucs = list(weights.keys())
    # random.choices przyjmuje wagi - przeliczamy procenty na ulamki
    probs = [weights[n] / 100 for n in nucs]
    return "".join(random.choices(nucs, weights=probs, k=length))


def calculate_stats(sequence: str) -> dict:
    """Zwraca słownik ze statystykami sekwencji.
    Klucze: 'A', 'C', 'G', 'T' (wartości float, %),
           'GC' (wartość float, %)."""
    length = len(sequence)
    if length == 0:
        return {"A": 0.0, "C": 0.0, "G": 0.0, "T": 0.0, "GC": 0.0}
    stats = {}
    # Liczymy procentowy udzial kazdego nukleotydu
    for nuc in "ACGT":
        stats[nuc] = (sequence.count(nuc) / length) * 100
    # GC-content to suma udzialow G i C
    stats["GC"] = stats["G"] + stats["C"]
    return stats


def insert_name(sequence: str, name: str) -> str:
    """Wstawia imię w losową pozycję sekwencji (małe litery).
    Imie jest wizualnie odroznialne dzieki malym literom,
    nie wchodzi w sklad sekwencji biologicznej."""
    pos = random.randint(0, len(sequence))
    return sequence[:pos] + name.lower() + sequence[pos:]


def format_fasta(seq_id: str, description: str,
                 sequence: str, line_width: int = 80) -> str:
    """Zwraca sformatowany rekord FASTA jako string.
    Naglowek zaczyna sie od '>', sekwencja lamana co line_width znakow."""
    # Naglowek: >ID opis (opis opcjonalny)
    if description:
        header = f">{seq_id} {description}"
    else:
        header = f">{seq_id}"
    lines = [header]
    # Lamanie sekwencji na linie o stalej szerokosci
    for i in range(0, len(sequence), line_width):
        lines.append(sequence[i:i + line_width])
    return "\n".join(lines) + "\n"


def validate_positive_int(prompt: str,
                          min_val: int = 1,
                          max_val: int = 100_000) -> int:
    """Pobiera od użytkownika liczbę całkowitą z zakresu.
    W przypadku błędu powtarza pytanie."""
    while True:
        try:
            value = int(input(prompt))
            if min_val <= value <= max_val:
                return value
            else:
                print(f"Błąd: wartość musi być liczbą całkowitą "
                      f"z zakresu [{min_val}, {max_val}].")
        except ValueError:
            print(f"Błąd: wartość musi być liczbą całkowitą "
                  f"z zakresu [{min_val}, {max_val}].")


def validate_seq_id(prompt: str) -> str:
    """Pobiera ID sekwencji - nie moze byc puste ani zawierac bialych znakow.
    Dodatkowo odrzuca znaki niedozwolone w nazwach plikow."""
    # Znaki, ktore moga powodowac problemy w nazwie pliku
    forbidden_chars = set('/\\:*?"<>|')
    while True:
        seq_id = input(prompt)
        if not seq_id:
            print("Błąd: ID nie może być puste.")
            continue
        if any(c.isspace() for c in seq_id):
            print("Błąd: ID nie może zawierać białych znaków.")
            continue
        if any(c in forbidden_chars for c in seq_id):
            print("Błąd: ID zawiera znaki niedozwolone w nazwie pliku.")
            continue
        return seq_id


def print_stats(stats: dict, length: int):
    """Wyswietla statystyki sekwencji w formacie wymaganym przez zadanie."""
    print(f"\nStatystyki sekwencji (n={length}):")
    for nuc in "ACGT":
        print(f"  {nuc}: {stats[nuc]:.2f}%")
    print(f"  GC-content: {stats['GC']:.2f}%")


# ---------------------------------------------------------------------------
# Funkcjonalnosc dodatkowa 1: Batch mode
# Uzytkownik moze wygenerowac wiele sekwencji naraz, kazda z unikalnym ID.
# Wszystkie zapisywane sa do jednego pliku multi-FASTA.
# ---------------------------------------------------------------------------

def batch_generate(count: int, length: int, description: str,
                   name: str, base_id: str, weights: dict = None) -> tuple:
    """Generuje wiele sekwencji, zwraca multi-FASTA i liste czystych sekwencji.
    Zwraca (fasta_content, sequences) gdzie sequences to lista krotek (id, raw_seq)."""
    fasta_parts = []
    sequences = []
    for i in range(1, count + 1):
        # Unikalny ID: bazowy_001, bazowy_002 itd.
        sid = f"{base_id}_{i:03d}"
        if weights:
            seq = generate_sequence_weighted(length, weights)
        else:
            seq = generate_sequence(length)
        sequences.append((sid, seq))
        # Imie wstawiane do wersji zapisywanej w pliku,
        # surowa sekwencja zachowana osobno do statystyk
        seq_with_name = insert_name(seq, name)
        fasta_parts.append(format_fasta(sid, description, seq_with_name))
    return "".join(fasta_parts), sequences


# ---------------------------------------------------------------------------
# Funkcjonalnosc dodatkowa 2: Konfigurowalny rozklad nukleotydow
# Uzytkownik podaje procentowy udzial A/C/G/T, suma musi wynosic 100%.
# ---------------------------------------------------------------------------

def get_nucleotide_weights() -> dict:
    """Pobiera procentowy udzial A/C/G/T. Waliduje sume do 100%."""
    while True:
        print("Podaj procentowy udział każdego nukleotydu (suma = 100):")
        try:
            a = float(input("  A = "))
            c = float(input("  C = "))
            g = float(input("  G = "))
            t = float(input("  T = "))
        except ValueError:
            print("Błąd: podaj wartości liczbowe.")
            continue
        if any(v < 0 for v in [a, c, g, t]):
            print("Błąd: wartości nie mogą być ujemne.")
            continue
        # Tolerancja 0.01 na bledy zaokraglen zmiennoprzecinkowych
        if abs(a + c + g + t - 100) > 0.01:
            print(f"Błąd: suma wynosi {a+c+g+t}%, a musi wynosić 100%.")
            continue
        return {"A": a, "C": c, "G": g, "T": t}


# ---------------------------------------------------------------------------
# Funkcjonalnosc dodatkowa 3: Wyszukiwanie motywow
# Program wyszukuje wskazany motyw (np. "ATG") i wypisuje pozycje
# wystapien (indeksowanie od 1, konwencja biologiczna).
# ---------------------------------------------------------------------------

def find_motif(sequence: str, motif: str) -> list:
    """Wyszukuje motyw w sekwencji, zwraca pozycje (od 1, konwencja biologiczna).
    Wyszukiwanie z nakladaniem - pozwala znalezc np. 'AA' w 'AAA' na poz. 1 i 2."""
    motif = motif.upper()
    positions = []
    start = 0
    # Przeszukujemy sekwencje iteracyjnie, przesuwajac sie o 1 po znalezieniu
    while True:
        pos = sequence.find(motif, start)
        if pos == -1:
            break
        positions.append(pos + 1)  # +1 bo konwencja biologiczna (od 1)
        start = pos + 1
    return positions


def search_motif_interactive(sequence: str):
    """Pyta uzytkownika o motyw i wyswietla pozycje wystapien."""
    motif = input("\nPodaj motyw do wyszukania (np. ATG, Enter = pomiń): ").strip()
    if not motif:
        return
    if not all(c in "ACGTacgt" for c in motif):
        print("Błąd: motyw może zawierać tylko znaki A, C, G, T.")
        return
    positions = find_motif(sequence, motif)
    if positions:
        print(f"Motyw '{motif.upper()}' na pozycjach: "
              f"{', '.join(map(str, positions))}")
        print(f"Liczba wystąpień: {len(positions)}")
    else:
        print(f"Motyw '{motif.upper()}' nie znaleziony.")


# ---------------------------------------------------------------------------
# Funkcjonalnosc dodatkowa 4: Nic komplementarna i odwrotnie komplementarna
# A<->T, C<->G. Odwrotnie komplementarna to komplementarna odwrocona 5'->3'.
# ---------------------------------------------------------------------------

# Tablica komplementarnosci zasad azotowych
COMPLEMENT = {"A": "T", "T": "A", "C": "G", "G": "C"}


def complementary_strand(sequence: str) -> str:
    """Zwraca nic komplementarna (A<->T, C<->G)."""
    return "".join(COMPLEMENT[ch] for ch in sequence)


def reverse_complement(sequence: str) -> str:
    """Zwraca nic odwrotnie komplementarna (komplementarna odwrocona)."""
    return complementary_strand(sequence)[::-1]


def generate_complement_records(seq_id: str, description: str,
                                sequence: str) -> str:
    """Tworzy rekordy FASTA dla nici komplementarnej i odwrotnie komplementarnej.
    Przyjmuje surowa sekwencje (bez imienia) - komplementarnosc dotyczy
    wylacznie nukleotydow biologicznych."""
    comp = complementary_strand(sequence)
    rev_comp = reverse_complement(sequence)
    fasta = format_fasta(f"{seq_id}_comp", "Nic komplementarna", comp)
    fasta += format_fasta(f"{seq_id}_revcomp",
                          "Nic odwrotnie komplementarna", rev_comp)
    return fasta


def main():
    """Glowna funkcja programu - zbiera dane od uzytkownika,
    generuje sekwencje, zapisuje do pliku i wyswietla wyniki."""

    # --- Pobranie danych od uzytkownika ---
    length = validate_positive_int("Podaj długość sekwencji: ")
    seq_id = validate_seq_id("Podaj ID sekwencji: ")
    description = input("Podaj opis sekwencji: ")
    name = input("Podaj imię: ")

    # --- Batch mode ---
    # Uzywamy validate_positive_int z wlasnym zakresem,
    # domyslnie 1 jesli uzytkownik pominie
    batch_input = input("Ile sekwencji wygenerować? (Enter = 1): ").strip()
    if batch_input == "":
        count = 1
    else:
        # Walidacja: musi byc liczba calkowita >= 1
        try:
            count = int(batch_input)
            if count < 1:
                print("Błąd: liczba sekwencji musi być >= 1. Ustawiam na 1.")
                count = 1
        except ValueError:
            print("Błąd: niepoprawna wartość. Ustawiam na 1.")
            count = 1

    # --- Konfigurowalny rozklad nukleotydow ---
    custom = input("Własny rozkład nukleotydów? (t/n): ").strip().lower()
    weights = get_nucleotide_weights() if custom in ("t", "tak") else None

    # --- Generowanie sekwencji ---
    if count > 1:
        # Batch mode: wiele sekwencji do jednego pliku multi-FASTA
        fasta_content, all_sequences = batch_generate(
            count, length, description, name, base_id=seq_id, weights=weights
        )
        filename = f"{seq_id}_batch.fasta"
    else:
        # Tryb pojedynczy: jedna sekwencja
        if weights:
            raw = generate_sequence_weighted(length, weights)
        else:
            raw = generate_sequence(length)
        all_sequences = [(seq_id, raw)]
        # Wstawiamy imie do wersji plikowej (male litery, wizualnie odroznialne)
        seq_with_name = insert_name(raw, name)
        fasta_content = format_fasta(seq_id, description, seq_with_name)
        filename = f"{seq_id}.fasta"

    # --- Zapis do pliku ---
    with open(filename, "w") as f:
        f.write(fasta_content)
    print(f"\nSekwencja zapisana do pliku: {filename}")

    # --- Statystyki dla kazdej sekwencji ---
    # Statystyki liczone na surowej sekwencji (bez imienia)
    for sid, seq in all_sequences:
        stats = calculate_stats(seq)
        if count > 1:
            print(f"\n--- {sid} ---")
        print_stats(stats, length)

    # --- Dalsza analiza na pierwszej sekwencji ---
    first_id, raw_sequence = all_sequences[0]

    # Wyszukiwanie motywu (na surowej sekwencji, bez imienia)
    search_motif_interactive(raw_sequence)

    # --- Nic komplementarna i odwrotnie komplementarna ---
    # Generowane z surowej sekwencji - komplementarnosc dotyczy
    # wylacznie nukleotydow, nie liter imienia
    comp = complementary_strand(raw_sequence)
    rev_comp = reverse_complement(raw_sequence)
    # Wyswietlamy poczatek nici, pelna wersja dostepna w pliku
    preview_len = min(60, len(raw_sequence))
    suffix = "..." if len(raw_sequence) > 60 else ""
    print(f"\nNić komplementarna:         {comp[:preview_len]}{suffix}")
    print(f"Nić odwr. komplementarna:   {rev_comp[:preview_len]}{suffix}")

    # Dopisanie rekordow komplementarnych do pliku FASTA
    # Uzywamy surowej sekwencji (raw_sequence) - bez imienia
    comp_fasta = generate_complement_records(first_id, description,
                                             raw_sequence)
    with open(filename, "a") as f:
        f.write(comp_fasta)
    print(f"Rekordy komplementarne dopisane do pliku: {filename}")

    print(f"\nGotowe! Plik: {os.path.abspath(filename)}")


if __name__ == "__main__":
    main()
