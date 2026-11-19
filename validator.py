"""Walidacja danych transakcyjnych z zachowaniem przyczyn odrzucenia."""

from datetime import date
from decimal import Decimal, InvalidOperation
import re

import pandas as pd

from loader import WYMAGANE_KOLUMNY


def _dodatnia_liczba_calkowita(wartosc: str) -> int | None:
    """Konwertuje dodatnią liczbę całkowitą albo zwraca None.

    Args:
        wartosc: Wartość tekstowa z CSV.

    Returns:
        Dodatnia liczba całkowita lub None przy niepoprawnym zapisie.
    """
    tekst = str(wartosc).strip()
    if not re.fullmatch(r"[0-9]+", tekst):
        return None
    liczba = int(tekst)
    return liczba if liczba > 0 else None


def _poprawna_cena(wartosc: str) -> Decimal | None:
    """Sprawdza dodatnią cenę w złotych z maksymalnie dwoma miejscami po kropce.

    Args:
        wartosc: Tekstowa cena z pliku CSV.

    Returns:
        Cena typu Decimal lub None dla niepoprawnego zapisu.
    """
    tekst = str(wartosc).strip()
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]{1,2})?", tekst):
        return None
    try:
        cena = Decimal(tekst)
    except InvalidOperation:
        return None
    return cena if cena > 0 else None


def sprawdz_dane(dane: pd.DataFrame) -> dict:
    """Weryfikuje wszystkie rekordy i odrzuca tylko wadliwe wiersze.

    Pierwsze wystąpienie poprawnego identyfikatora jest zachowywane.
    Powtórzenia identyfikatora są odrzucane, nawet jeśli pierwszy rekord
    z tym identyfikatorem miał inne błędy. Numer wiersza obejmuje nagłówek.

    Args:
        dane: Dane z loader.wczytaj_dane(), w kolejności wierszy CSV.

    Returns:
        Słownik z kluczami: poprawne, odrzucone, liczba_wszystkich.

    Raises:
        ValueError: Jeśli wejściowa ramka nie zawiera wymaganych kolumn.
    """
    brakujace = set(WYMAGANE_KOLUMNY) - set(dane.columns)
    if brakujace:
        raise ValueError(f"Brak wymaganych kolumn: {', '.join(sorted(brakujace))}")

    poprawne = []
    odrzucone = []
    widziane_id = set()

    for numer_wiersza, (_, rekord) in enumerate(dane.iterrows(), start=2):
        bledy = []
        identyfikator = _dodatnia_liczba_calkowita(rekord["id_transakcji"])
        if identyfikator is None:
            bledy.append("Niepoprawny identyfikator transakcji")
        elif identyfikator in widziane_id:
            bledy.append("Zduplikowany identyfikator transakcji")
        else:
            widziane_id.add(identyfikator)

        tekst_daty = str(rekord["data"]).strip()
        try:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", tekst_daty):
                raise ValueError("Nieprawidłowy format")
            data_sprzedazy = date.fromisoformat(tekst_daty)
        except ValueError:
            data_sprzedazy = None
            bledy.append("Niepoprawna data (wymagane RRRR-MM-DD)")

        produkt = str(rekord["produkt"]).strip()
        kategoria = str(rekord["kategoria"]).strip()
        if not produkt:
            bledy.append("Brak nazwy produktu")
        if not kategoria:
            bledy.append("Brak kategorii")

        ilosc = _dodatnia_liczba_calkowita(rekord["ilosc"])
        if ilosc is None:
            bledy.append("Ilość musi być dodatnią liczbą całkowitą")

        cena = _poprawna_cena(rekord["cena_jednostkowa"])
        if cena is None:
            bledy.append("Cena musi być dodatnią liczbą z maksymalnie 2 miejscami po kropce")

        if bledy:
            odrzucone.append({
                "wiersz_csv": numer_wiersza,
                **{kolumna: rekord[kolumna] for kolumna in WYMAGANE_KOLUMNY},
                "przyczyna": "; ".join(bledy),
            })
        else:
            poprawne.append({
                "id_transakcji": identyfikator,
                "data": data_sprzedazy,
                "produkt": produkt,
                "kategoria": kategoria,
                "ilosc": ilosc,
                "cena_jednostkowa": cena,
            })

    return dict(
        poprawne=pd.DataFrame(poprawne, columns=WYMAGANE_KOLUMNY),
        odrzucone=pd.DataFrame(
            odrzucone, columns=["wiersz_csv", *WYMAGANE_KOLUMNY, "przyczyna"]
        ),
        liczba_wszystkich=len(dane),
    )
