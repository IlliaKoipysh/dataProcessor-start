
import pytest
import pandas as pd

from datetime import date
from decimal import Decimal
from validator import sprawdz_dane
from loader import WYMAGANE_KOLUMNY


# Przygotowanie przykładowego rekordu
def poprawny_rekord():
    return {
        "id_transakcji": "1",
        "data": "2026-01-15",
        "produkt": "Mysz",
        "kategoria": "Elektronika",
        "ilosc": "2",
        "cena_jednostkowa": "49.99"
    }


# Test poprawnego rekordu
def test_poprawny_rekord():
    # ARRANGE
    dane = pd.DataFrame([poprawny_rekord()])

    # ACT
    wynik = sprawdz_dane(dane)

    # ASSERT
    assert wynik["liczba_wszystkich"] == 1
    assert len(wynik["poprawne"]) == 1
    assert wynik["odrzucone"].empty

    rekord = wynik["poprawne"].iloc[0]

    assert rekord["id_transakcji"] == 1
    assert rekord["data"] == date(2026, 1, 15)
    assert rekord["produkt"] == "Mysz"
    assert rekord["ilosc"] == 2
    assert rekord["cena_jednostkowa"] == Decimal("49.99")


# Test niepoprawnego identyfikatora
def test_niepoprawny_id():
    rekord = poprawny_rekord()
    rekord["id_transakcji"] = "-1"

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert len(wynik["odrzucone"]) == 1
    assert "Niepoprawny identyfikator" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test niepoprawnej daty
def test_niepoprawna_data():
    rekord = poprawny_rekord()
    rekord["data"] = "2026-02-30"

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert "Niepoprawna data" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test braku nazwy produktu
def test_brak_produktu():
    rekord = poprawny_rekord()
    rekord["produkt"] = ""

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert "Brak nazwy produktu" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test braku kategorii
def test_brak_kategorii():
    rekord = poprawny_rekord()
    rekord["kategoria"] = ""

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert "Brak kategorii" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test niepoprawnych ilości
@pytest.mark.parametrize(
    "ilosc", ["0", "-2", "1.5", "abc", ""]
)
def test_niepoprawna_ilosc(ilosc):
    rekord = poprawny_rekord()
    rekord["ilosc"] = ilosc

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert len(wynik["odrzucone"]) == 1
    assert "Ilość musi być dodatnią" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test niepoprawnych cen
@pytest.mark.parametrize(
    "cena", ["0", "-5", "49.999", "49,99", "abc", ""]
)
def test_niepoprawna_cena(cena):
    rekord = poprawny_rekord()
    rekord["cena_jednostkowa"] = cena

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert len(wynik["odrzucone"]) == 1
    assert "Cena musi być dodatnią" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test powtarzających się identyfikatorów
def test_duplikat_id():
    dane = pd.DataFrame([
        poprawny_rekord(),
        poprawny_rekord()
    ])

    wynik = sprawdz_dane(dane)

    assert len(wynik["poprawne"]) == 1
    assert len(wynik["odrzucone"]) == 1
    assert wynik["liczba_wszystkich"] == 2

    assert "Zduplikowany identyfikator" in (
        wynik["odrzucone"].iloc[0]["przyczyna"]
    )


# Test duplikatu po odrzuconym rekordzie
def test_duplikat_po_blednym_rekordzie():
    pierwszy = poprawny_rekord()
    pierwszy["ilosc"] = "0"

    drugi = poprawny_rekord()

    dane = pd.DataFrame([pierwszy, drugi])
    wynik = sprawdz_dane(dane)

    assert wynik["poprawne"].empty
    assert len(wynik["odrzucone"]) == 2
    assert "Zduplikowany identyfikator" in (
        wynik["odrzucone"].iloc[1]["przyczyna"]
    )


# Test kilku błędów w jednym rekordzie
def test_wiele_bledow():
    rekord = poprawny_rekord()
    rekord["produkt"] = ""
    rekord["kategoria"] = ""
    rekord["ilosc"] = "0"

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    przyczyna = wynik["odrzucone"].iloc[0]["przyczyna"]

    assert "Brak nazwy produktu" in przyczyna
    assert "Brak kategorii" in przyczyna
    assert "Ilość musi być dodatnią" in przyczyna


# Test danych poprawnych i niepoprawnych
def test_dane_mieszane():
    poprawny = poprawny_rekord()

    niepoprawny = poprawny_rekord()
    niepoprawny["id_transakcji"] = "2"
    niepoprawny["ilosc"] = "-5"

    dane = pd.DataFrame([poprawny, niepoprawny])
    wynik = sprawdz_dane(dane)

    assert wynik["liczba_wszystkich"] == 2
    assert len(wynik["poprawne"]) == 1
    assert len(wynik["odrzucone"]) == 1


# Test numeru odrzuconego wiersza CSV
def test_numer_wiersza():
    rekord = poprawny_rekord()
    rekord["ilosc"] = "0"

    dane = pd.DataFrame([rekord])
    wynik = sprawdz_dane(dane)

    assert wynik["odrzucone"].iloc[0]["wiersz_csv"] == 2


# Przypadek brzegowy - puste dane
def test_puste_dane():
    dane = pd.DataFrame(columns=WYMAGANE_KOLUMNY)

    wynik = sprawdz_dane(dane)

    assert wynik["liczba_wszystkich"] == 0
    assert wynik["poprawne"].empty
    assert wynik["odrzucone"].empty


# Test braku wymaganej kolumny
def test_brak_kolumny():
    dane = pd.DataFrame([poprawny_rekord()])
    dane = dane.drop(columns=["produkt"])

    with pytest.raises(
        ValueError,
        match="Brak wymaganych kolumn"
    ):
        sprawdz_dane(dane)

def test_sprawdz_dane_wszystkie_poprawne(dane_sprzedazowe):
    wynik = sprawdz_dane(dane_sprzedazowe)

    assert  wynik["liczba_wszystkich"] == 3
    assert  len(wynik["poprawne"]) == 3
    assert  len(wynik["odrzucone"]) == 0

#testowanie dat
@pytest.mark.parametrize(
    "tekst_daty",
       [
           "2024-02-29",
           "2026-01-01",
           "2026-12-31",
           "0001-01-01",
           "9999-12-31"
       ]
)
def test_sprawdz_dane_poprawne_daty(poprawne_dane, tekst_daty):
    poprawne_dane.loc[0, "data"] = tekst_daty

    wynik = sprawdz_dane(poprawne_dane)

    assert len(wynik["poprawne"]) == 1
    assert wynik["odrzucone"].empty