# Numer albumu: s30688
# Data: 2026-05-07
# Generator losowych sekwencji DNA w formacie FASTA

import random


def generate_sequence(length: int) -> str:
    """Zwraca losową sekwencję DNA o zadanej długości."""
    nucleotides = "ACGT"
    return "".join(random.choice(nucleotides) for _ in range(length))


def calculate_stats(sequence: str) -> dict:
    """Zwraca słownik ze statystykami sekwencji.
    Klucze: 'A', 'C', 'G', 'T' (wartości float, %),
           'GC' (wartość float, %)."""
    length = len(sequence)
    stats = {}
    for nuc in "ACGT":
        stats[nuc] = (sequence.count(nuc) / length) * 100
    stats["GC"] = stats["G"] + stats["C"]
    return stats


def insert_name(sequence: str, name: str) -> str:
    """Wstawia imię w losową pozycję sekwencji.
    Imię zapisane małymi literami, żeby odróżnić od nukleotydów."""
    pos = random.randint(0, len(sequence))
    return sequence[:pos] + name.lower() + sequence[pos:]


def format_fasta(seq_id: str, description: str,
                 sequence: str, line_width: int = 80) -> str:
    """Zwraca sformatowany rekord FASTA jako string."""
    # naglowek: >ID opis
    if description:
        header = f">{seq_id} {description}"
    else:
        header = f">{seq_id}"

    # lamanie sekwencji na linie po line_width znakow
    lines = [header]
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
                print(f"Błąd: wartość musi być liczbą całkowitą z zakresu [{min_val}, {max_val}].")
        except ValueError:
            print(f"Błąd: wartość musi być liczbą całkowitą z zakresu [{min_val}, {max_val}].")


def validate_seq_id(prompt: str) -> str:
    """Pobiera ID sekwencji i sprawdza czy nie zawiera bialych znakow."""
    while True:
        seq_id = input(prompt)
        if seq_id and not any(c.isspace() for c in seq_id):
            return seq_id
        print("Błąd: ID nie może być puste ani zawierać białych znaków.")


def main():
    """Główna funkcja programu."""
    # pobranie danych od uzytkownika
    length = validate_positive_int("Podaj długość sekwencji: ")
    seq_id = validate_seq_id("Podaj ID sekwencji: ")
    description = input("Podaj opis sekwencji: ")
    name = input("Podaj imię: ")

    # generowanie sekwencji
    sequence = generate_sequence(length)

    # statystyki (liczone przed wstawieniem imienia)
    stats = calculate_stats(sequence)

    # wstawienie imienia w losowe miejsce
    sequence_with_name = insert_name(sequence, name)

    # zapis do pliku FASTA
    fasta_content = format_fasta(seq_id, description, sequence_with_name)
    filename = f"{seq_id}.fasta"
    with open(filename, "w") as f:
        f.write(fasta_content)

    print(f"\nSekwencja zapisana do pliku: {filename}")

    # wypisanie statystyk
    print(f"\nStatystyki sekwencji (n={length}):")
    for nuc in "ACGT":
        print(f"  {nuc}: {stats[nuc]:.2f}%")
    print(f"  GC-content: {stats['GC']:.2f}%")


if __name__ == "__main__":
    main()