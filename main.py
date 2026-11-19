"""Interaktywne menu aplikacji DataProcessor.

Uruchomienie: python main.py (bez argumentów wiersza poleceń).
"""

from pathlib import Path
import re
import time

import pandas as pd

from analyzer import analizuj_sprzedaz
from exporter import BladEksportu, zapisz_odrzucone, zapisz_raport
from loader import BladWczytywania, lista_plikow, wczytaj_dane
from validator import sprawdz_dane

KATALOG_PROJEKTU = Path(__file__).resolve().parent
KATALOG_DANYCH = KATALOG_PROJEKTU / "data"
KATALOG_WYNIKOW = KATALOG_PROJEKTU / "output"


def utworz_stan() -> dict:
    """Tworzy pusty stan sesji aplikacji.

    Returns:
        dict: Słownik przechowujący dane, wyniki i czasy operacji.
    """
    return {
        "nazwa_pliku": None,
        "dane": None,
        "walidacja": None,
        "raport": None,
        "czas_walidacji": None,
        "czas_analizy": None,
    }


def wybierz_plik() -> Path | None:
    """Wyświetla pliki CSV i prosi użytkownika o wybór.

    Returns:
        Ścieżka wybranego pliku albo None po anulowaniu.

    Raises:
        BladWczytywania: Jeśli nie można odczytać katalogu wejściowego.
    """
    pliki = lista_plikow(KATALOG_DANYCH)
    if not pliki:
        print("W katalogu data/ nie znaleziono plików CSV.")
        return None
    print("\nDostępne pliki:")
    for numer, plik in enumerate(pliki, start=1):
        print(f"  {numer}. {plik.name}")
    print("  0. Anuluj")
    while True:
        wybor = input("Wybierz numer pliku: ").strip()
        if wybor == "0":
            return None
        if wybor.isascii() and wybor.isdecimal() and 1 <= int(wybor) <= len(pliki):
            return pliki[int(wybor) - 1]
        print("Niepoprawny numer. Wybierz pozycję z listy.")


def wczytaj_w_menu(stan: dict) -> None:
    """Wczytuje wskazany plik i czyści wyniki poprzedniego przetwarzania.

    Args:
        stan: Aktualny stan aplikacji, modyfikowany po udanym wczytaniu.
    """
    try:
        sciezka = wybierz_plik()
        if sciezka is None:
            return
        dane = wczytaj_dane(sciezka)
    except BladWczytywania as blad:
        print(f"Błąd wczytywania: {blad}")
        return
    stan['nazwa_pliku'] = sciezka.name
    stan['dane'] = dane
    stan['walidacja'] = None
    stan['raport'] = None
    stan['czas_walidacji'] = None
    stan['czas_analizy'] = None
    print(f"Wczytano {len(dane)} rekordów z pliku {sciezka.name}.")


def pokaz_dane(stan: dict) -> None:
    """Wyświetla podgląd pierwszych dziesięciu rekordów.

    Args:
        stan: Stan zawierający dane do wyświetlenia.
    """
    if stan['dane'] is None:
        print("Najpierw wczytaj plik CSV (opcja 1).")
        return
    print(f"\nPlik: {stan['nazwa_pliku']}; liczba rekordów: {len(stan['dane'])}")
    print(stan['dane'].head(10).to_string(index=False))


def wykonaj_walidacje(stan: dict) -> None:
    """Sprawdza rekordy i prezentuje podsumowanie błędów.

    Args:
        stan: Stan aplikacji, do którego zapisywany jest wynik walidacji.
    """
    if stan['dane'] is None:
        print("Najpierw wczytaj plik CSV (opcja 1).")
        return
    poczatek = time.perf_counter()
    wynik = sprawdz_dane(stan['dane'])
    stan['czas_walidacji'] = time.perf_counter() - poczatek
    stan['walidacja'] = wynik
    stan['raport'] = None
    stan['czas_analizy'] = None
    print(f"\nSprawdzono: {wynik['liczba_wszystkich']}")
    print(f"Poprawne: {len(wynik['poprawne'])}")
    print(f"Odrzucone: {len(wynik['odrzucone'])}")
    if not wynik['odrzucone'].empty:
        print("\nPierwsze błędy (maksymalnie 10):")
        print(wynik['odrzucone'][["wiersz_csv", "przyczyna"]].head(10).to_string(index=False))
    print(f"Czas walidacji: {stan['czas_walidacji']:.4f} s")


def wykonaj_analize(stan: dict) -> None:
    """Oblicza statystyki dla rekordów, które przeszły walidację.

    Args:
        stan: Stan z wynikiem walidacji, uzupełniany o raport.
    """
    if stan['walidacja'] is None:
        print("Najpierw sprawdź poprawność danych (opcja 3).")
        return
    if stan['walidacja']['poprawne'].empty:
        print("Brak poprawnych rekordów do analizy.")
        return
    poczatek = time.perf_counter()
    raport = analizuj_sprzedaz(stan['walidacja']['poprawne'])
    stan['czas_analizy'] = time.perf_counter() - poczatek
    stan['raport'] = raport
    print(f"\nLiczba transakcji: {raport['liczba_transakcji']}")
    print(f"Sprzedane sztuki: {raport['sprzedane_sztuki']}")
    print(f"Przychód: {raport['przychod']:.2f} zł")
    print("\nSprzedaż według kategorii:")
    print(raport['wedlug_kategorii'].to_string(index=False))
    print("\nPięć produktów o najwyższym przychodzie:")
    print(raport['wedlug_produktow'].head(5).to_string(index=False))
    print(f"Czas analizy: {stan['czas_analizy']:.4f} s")


def zapytaj_o_nazwe(domyślna: str) -> Path:
    """Pobiera bezpieczną nazwę pliku docelowego w katalogu output/.

    Args:
        domyślna: Nazwa sugerowana użytkownikowi, łącznie z .csv.

    Returns:
        Ścieżka docelowa wewnątrz katalogu output/.
    """
    while True:
        nazwa = input(f"Nazwa pliku [{domyślna}]: ").strip() or domyślna
        if re.fullmatch(r"[\w .-]+\.csv", nazwa, flags=re.IGNORECASE) and nazwa not in {".", ".."}:
            sciezka = KATALOG_WYNIKOW / nazwa
            if sciezka.exists():
                potwierdzenie = input("Plik istnieje. Nadpisać? [t/N]: ").strip().lower()
                if potwierdzenie != "t":
                    print("Wybierz inną nazwę pliku.")
                    continue
            return sciezka
        print("Podaj nazwę pliku CSV (bez ścieżki i znaków specjalnych).")


def eksportuj_w_menu(stan: dict) -> None:
    """Zapisuje raport i opcjonalnie błędne rekordy do katalogu output/.

    Args:
        stan: Stan zawierający raport i wynik walidacji.
    """
    if stan['raport'] is None or stan['walidacja'] is None:
        print("Najpierw wykonaj walidację i analizę (opcje 3 i 4).")
        return
    print("\n1. Raport według kategorii")
    print("2. Lista odrzuconych rekordów")
    print("0. Anuluj")
    wybor = input("Wybierz rodzaj eksportu: ").strip()
    if wybor not in {"1", "2"}:
        print("Anulowano eksport." if wybor == "0" else "Niepoprawna opcja eksportu.")
        return
    nazwa = "raport_kategorie.csv" if wybor == "1" else "odrzucone_rekordy.csv"
    sciezka = zapytaj_o_nazwe(nazwa)
    try:
        if wybor == "1":
            zapisz_raport(stan['raport'], sciezka)
        else:
            zapisz_odrzucone(stan['walidacja']['odrzucone'], sciezka)
    except BladEksportu as blad:
        print(f"Błąd eksportu: {blad}")
        return
    print(f"Zapisano plik: {sciezka}")


def pokaz_podsumowanie(stan: dict) -> None:
    """Wyświetla stan przetwarzania oraz dostępne pomiary czasu.

    Args:
        stan: Aktualny stan aplikacji.
    """
    if stan['dane'] is None:
        print("Nie wczytano jeszcze danych.")
        return
    print(f"\nPlik: {stan['nazwa_pliku']}")
    print(f"Wczytane rekordy: {len(stan['dane'])}")
    if stan['walidacja'] is None:
        print("Walidacja: jeszcze nie wykonano")
    else:
        print(f"Poprawne rekordy: {len(stan['walidacja']['poprawne'])}")
        print(f"Odrzucone rekordy: {len(stan['walidacja']['odrzucone'])}")
        print(f"Czas walidacji: {stan['czas_walidacji']:.4f} s")
    if stan['raport'] is None:
        print("Analiza: jeszcze nie wykonano")
    else:
        print(f"Przychód: {stan['raport']['przychod']:.2f} zł")
        print(f"Czas analizy: {stan['czas_analizy']:.4f} s")


def uruchom() -> None:
    """Uruchamia pętlę menu aż do wybrania zakończenia programu.

    Returns:
        None. Funkcja kończy działanie po wybraniu opcji 0.
    """
    stan = utworz_stan()
    operacje = {
        "1": wczytaj_w_menu,
        "2": pokaz_dane,
        "3": wykonaj_walidacje,
        "4": wykonaj_analize,
        "5": eksportuj_w_menu,
        "6": pokaz_podsumowanie,
    }
    while True:
        print("\n=== DATAPROCESSOR ===")
        print("1. Wczytaj plik CSV")
        print("2. Wyświetl dane")
        print("3. Sprawdź poprawność danych")
        print("4. Analizuj sprzedaż")
        print("5. Eksportuj raport lub błędne rekordy")
        print("6. Wyświetl podsumowanie przetwarzania")
        print("0. Zakończ")
        wybor = input("Wybierz opcję: ").strip()
        if wybor == "0":
            print("Zakończono pracę z DataProcessor.")
            return
        operacja = operacje.get(wybor)
        if operacja is None:
            print("Niepoprawna opcja. Wybierz liczbę od 0 do 6.")
        else:
            operacja(stan)


if __name__ == "__main__":
    try:
        uruchom()
    except (KeyboardInterrupt, EOFError):
        print("\nPrzerwano działanie aplikacji.")
