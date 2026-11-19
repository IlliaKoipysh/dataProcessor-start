"""Obliczanie statystyk sprzedaży na podstawie poprawnych danych."""

from decimal import Decimal
import pandas as pd


def analizuj_sprzedaz(poprawne: pd.DataFrame) -> dict:
    """Analizuje poprawne transakcje, bez modyfikowania danych wejściowych.

    Kwoty obliczane są w groszach jako liczby całkowite, co pozwala uniknąć
    błędów zaokrągleń charakterystycznych dla arytmetyki float.

    Args:
        poprawne: Ramka poprawnych rekordów z validator.sprawdz_dane().

    Returns:
        Słownik ze statystykami i tabelami agregacji, również dla pustych danych.

    Raises:
        ValueError: Gdy brakuje wymaganych kolumn analitycznych.
    """
    wymagane = {"produkt", "kategoria", "ilosc", "cena_jednostkowa"}
    if not wymagane.issubset(poprawne.columns):
        raise ValueError("Brak kolumn potrzebnych do analizy sprzedaży.")

    dane = poprawne.copy()
    dane["przychod_grosze"] = [
        int(Decimal(str(ilosc)) * Decimal(str(cena)) * 100)
        for ilosc, cena in zip(dane["ilosc"], dane["cena_jednostkowa"])
    ]

    def grupuj(kolumna: str) -> pd.DataFrame:
        """Agreguje sztuki i przychód według wskazanej kolumny."""
        if dane.empty:
            return pd.DataFrame(columns=[kolumna, "sprzedane_sztuki", "przychod_zl"])
        wynik = (
            dane.groupby(kolumna, as_index=False)
            .agg(sprzedane_sztuki=("ilosc", "sum"), przychod_grosze=("przychod_grosze", "sum"))
            .sort_values(["przychod_grosze", kolumna], ascending=[False, True])
        )
        wynik["przychod_zl"] = wynik["przychod_grosze"].map(
            lambda grosze: Decimal(int(grosze)) / 100
        )
        return wynik.drop(columns="przychod_grosze").reset_index(drop=True)

    suma_groszy = sum(int(wartosc) for wartosc in dane["przychod_grosze"])
    return dict(
        liczba_transakcji=len(dane),
        sprzedane_sztuki=sum(int(wartosc) for wartosc in dane["ilosc"]),
        przychod=Decimal(suma_groszy) / 100,
        wedlug_kategorii=grupuj("kategoria"),
        wedlug_produktow=grupuj("produkt"),
    )
