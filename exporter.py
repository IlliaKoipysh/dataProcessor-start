"""Eksport raportów i listy odrzuconych rekordów do plików CSV."""

from pathlib import Path
import pandas as pd



class BladEksportu(OSError):
    """Oznacza niepowodzenie zapisu pliku wynikowego."""


def zapisz_raport(raport: dict, sciezka: Path) -> Path:
    """Zapisuje raport sprzedaży według kategorii w pliku CSV.

    Args:
        raport: Wynik analizy sprzedaży.
        sciezka: Docelowa ścieżka pliku CSV.

    Returns:
        Ścieżka do zapisanego pliku.

    Raises:
        BladEksportu: Gdy zapis lub utworzenie katalogu się nie powiedzie.
    """
    return _zapisz_tabele(raport["wedlug_kategorii"], sciezka)


def zapisz_odrzucone(odrzucone: pd.DataFrame, sciezka: Path) -> Path:
    """Eksportuje błędne rekordy wraz z numerem wiersza i przyczyną odrzucenia.

    Args:
        odrzucone: Ramka błędnych rekordów z walidatora.
        sciezka: Docelowa ścieżka CSV.

    Returns:
        Ścieżka do zapisanego pliku, również gdy brak odrzuconych rekordów.

    Raises:
        BladEksportu: Gdy plik nie może zostać zapisany.
    """
    return _zapisz_tabele(odrzucone, sciezka)


def _zapisz_tabele(dane: pd.DataFrame, sciezka: Path) -> Path:
    """Zapisuje ramkę CSV w UTF-8 z BOM dla zgodności z Excelem."""
    try:
        sciezka.parent.mkdir(parents=True, exist_ok=True)
        dane.to_csv(sciezka, index=False, encoding="utf-8-sig")
    except (OSError, ValueError) as blad:
        raise BladEksportu(f"Nie udało się zapisać pliku {sciezka}: {blad}") from blad
    return sciezka
