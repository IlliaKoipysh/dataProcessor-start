
# DataProcessor

DataProcessor to konsolowa aplikacja napisana w języku Python, służąca do wczytywania, walidacji i analizy danych sprzedażowych zapisanych w plikach CSV.

Projekt stanowi podstawę praktycznego szkolenia **„Testowanie, automatyzacja i dystrybucja aplikacji Python”**.

Podczas szkolenia aplikacja będzie stopniowo rozbudowywana o testy jednostkowe, logowanie, diagnostykę, automatyzację kontroli jakości oraz mechanizmy dystrybucji oprogramowania.

## Spis treści

1. [Technologie](#1-technologie)
2. [Struktura projektu](#2-struktura-projektu)
3. [Instalacja i uruchomienie](#3-instalacja-i-uruchomienie)
4. [Funkcjonalności aplikacji](#4-funkcjonalności-aplikacji)
5. [Dane wejściowe](#5-dane-wejściowe)
6. [Testowanie aplikacji](#6-testowanie-aplikacji)
7. [Logowanie i monitoring](#7-logowanie-i-monitoring)
8. [GitHub Actions i kontrola jakości](#8-github-actions-i-kontrola-jakości)
9. [Wersjonowanie i dystrybucja](#9-wersjonowanie-i-dystrybucja)

---

## 1. Technologie

Projekt startowy wykorzystuje:

- **Python** – język programowania aplikacji.
- **Pandas** – wczytywanie, przetwarzanie i analiza danych.
- **CSV** – format danych wejściowych i raportów.
- **Git i GitHub** – kontrola wersji i przechowywanie kodu.

W kolejnych etapach szkolenia zostaną wykorzystane również:

- pytest i pytest-cov
- logging
- Ruff
- GitHub Actions
- pyproject.toml i build
- Docker
- GitHub Container Registry (GHCR)

## 2. Struktura projektu

```text
dataprocessor/
│
├── data/
│   ├── sales_valid.csv
│   └── sales_invalid.csv
│
├── output/
│   └── .gitkeep
│
├── main.py
├── loader.py
├── validator.py
├── analyzer.py
├── exporter.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

### Opis plików

| Plik | Opis |
|---|---|
| `main.py` | Menu konsolowe i obsługa aplikacji |
| `loader.py` | Wczytywanie danych z plików CSV |
| `validator.py` | Sprawdzanie poprawności rekordów |
| `analyzer.py` | Analiza danych sprzedażowych |
| `exporter.py` | Eksport raportów do CSV |
| `requirements.txt` | Zależności projektu |
| `.gitignore` | Pliki i katalogi ignorowane przez Git |

Katalog `data/` zawiera przykładowe dane wejściowe, natomiast `output/` służy do przechowywania wygenerowanych raportów.

## 3. Instalacja i uruchomienie

### 3.1. Wymagania

Do uruchomienia aplikacji potrzebne są:

- Python 3.12 lub nowszy
- pip
- terminal systemowy
- dostęp do plików projektu

### 3.2. Utworzenie środowiska wirtualnego

Windows:

```cmd
python -m venv .venv
```

Linux / macOS:

```bash
python3 -m venv .venv
```

### 3.3. Aktywacja środowiska

Windows (CMD):

```cmd
.venv\Scripts\activate
```

Linux / macOS:

```bash
source .venv/bin/activate
```

### 3.4. Instalacja zależności

```bash
python -m pip install -r requirements.txt
```

### 3.5. Uruchomienie aplikacji

```bash
python main.py
```

Po uruchomieniu wyświetlone zostanie menu główne.

## 4. Funkcjonalności aplikacji

### Menu główne

```text
=== DATAPROCESSOR ===

1. Wczytaj plik CSV
2. Wyświetl dane
3. Sprawdź poprawność danych
4. Analizuj sprzedaż
5. Eksportuj raport lub błędne rekordy
6. Wyświetl podsumowanie przetwarzania
0. Zakończ
```

### 4.1. Wczytywanie danych

Użytkownik wybiera plik CSV z katalogu `data/`.

Aplikacja sprawdza dostępność pliku, jego strukturę oraz możliwość odczytu. Po poprawnym wczytaniu wyświetla liczbę rekordów.

### 4.2. Wyświetlanie danych

Aplikacja wyświetla pierwszych 10 rekordów wczytanego pliku oraz informację o liczbie wszystkich rekordów.

### 4.3. Walidacja danych

Walidacja obejmuje:

- obecność wymaganych wartości,
- poprawność identyfikatorów transakcji,
- unikalność identyfikatorów,
- poprawność dat,
- poprawność ilości,
- poprawność cen,
- kontrolę nazw produktów i kategorii.

Niepoprawne rekordy są odrzucane, a poprawne mogą zostać wykorzystane do dalszej analizy.

Aplikacja wyświetla liczbę poprawnych i odrzuconych rekordów oraz przykładowe przyczyny błędów.

### 4.4. Analiza sprzedaży

Aplikacja oblicza:

- liczbę poprawnych transakcji,
- łączną liczbę sprzedanych sztuk,
- całkowity przychód,
- sprzedaż według kategorii,
- sprzedaż według produktów.

Wyświetla również pięć produktów generujących najwyższy przychód.

### 4.5. Eksport wyników

Użytkownik może zapisać do katalogu `output/`:

1. Raport sprzedaży według kategorii.
2. Listę odrzuconych rekordów wraz z przyczynami błędów.

Nazwa pliku jest podawana podczas eksportu.

### 4.6. Podsumowanie przetwarzania

Aplikacja wyświetla:

- nazwę wczytanego pliku,
- liczbę rekordów,
- liczbę poprawnych i odrzuconych rekordów,
- czas walidacji,
- całkowity przychód,
- czas analizy.

Dostępność poszczególnych informacji zależy od wcześniej wykonanych operacji.

## 5. Dane wejściowe

Aplikacja korzysta z plików CSV zawierających dane sprzedażowe.

### Struktura danych

| Kolumna | Opis |
|---|---|
| `id_transakcji` | Identyfikator transakcji |
| `data` | Data sprzedaży |
| `produkt` | Nazwa produktu |
| `kategoria` | Kategoria produktu |
| `ilosc` | Liczba sprzedanych sztuk |
| `cena_jednostkowa` | Cena jednostkowa produktu |

### Zestawy danych

**sales_valid.csv**

Zawiera 200 poprawnych rekordów sprzedażowych.

**sales_invalid.csv**

Zawiera 200 rekordów, w tym 160 poprawnych i 40 zawierających błędy.

Drugi zestaw umożliwia sprawdzenie działania mechanizmów walidacji i obsługi niepoprawnych danych.

---

## 6. Testowanie aplikacji

*Sekcja do uzupełnienia podczas szkolenia.*

### 6.1. Przygotowanie środowiska testowego

### 6.2. Testy jednostkowe z pytest

### 6.3. Parametryzacja testów

### 6.4. Testowanie przypadków brzegowych

### 6.5. Uruchamianie testów

## 7. Logowanie i monitoring

*Sekcja do uzupełnienia podczas szkolenia.*

### 7.1. Konfiguracja modułu logging

### 7.2. Poziomy logowania

### 7.3. Zapisywanie i rotacja logów

### 7.4. Rejestrowanie wyjątków

### 7.5. Diagnostyka i pomiar czasu operacji

### 7.6. Monitorowanie działania aplikacji

## 8. GitHub Actions i kontrola jakości

*Sekcja do uzupełnienia podczas szkolenia.*

### 8.1. Continuous Integration

### 8.2. Konfiguracja workflow GitHub Actions

### 8.3. Automatyczne uruchamianie testów

### 8.4. Kontrola jakości kodu z Ruff

### 8.5. Raporty testów i pokrycia kodu

## 9. Wersjonowanie i dystrybucja

*Sekcja do uzupełnienia podczas szkolenia.*

### 9.1. Wersjonowanie semantyczne

### 9.2. Tagi Git i wydania aplikacji

### 9.3. Konfiguracja pyproject.toml

### 9.4. Budowanie pakietu WHL

### 9.5. Instalacja pakietu

### 9.6. Przygotowanie Dockerfile

### 9.7. Budowanie obrazu Docker

### 9.8. Publikacja obrazu w GitHub Container Registry

### 9.9. Pobieranie i uruchamianie opublikowanej aplikacji
