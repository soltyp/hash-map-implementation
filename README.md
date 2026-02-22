# Słowniki z Haszowaniem

Implementacja dwóch słowników używających haszowania do rozwiązywania kolizji.

---

## Struktura projektu
```
slowniki.py          # Plik główny z implementacją
README.md            # Ten plik
```

---

## Zaimplementowane słowniki

### 1. **ChainHashDict** - Metoda łańcuchowa
Słownik rozwiązujący kolizje za pomocą metody łańcuchowej (tablica list).

### 2. **OpenAddressDict** - Adresowanie otwarte liniowe
Słownik rozwiązujący kolizje za pomocą adresowania otwartego liniowego.

---

## Funkcjonalności

### Dla obu słowników:

- **Operacja `insert`** - wstawianie elementów
- **Operacja `find`** - wyszukiwanie elementów
- **Operacja `delete`** - usuwanie elementów
- **Unikanie duplikatów kluczy** - każdy klucz występuje tylko raz
- **Kod zorientowany obiektowo** - operacje jako metody klas

---

## Algorytmy

### Rehaszowanie - **OBA SŁOWNIKI**

**ChainHashDict:**
- Zwiększanie tablicy gdy: `size > capacity × 2.0` czyli jak średnio będzie 2 na bucket
- Zmniejszanie tablicy gdy: `size < capacity × 0.5` czyli jak średnio będzie 0,5 na bucket
- Implementacja: metoda `_rehash()` wywołująca `_new_data()`

**OpenAddressDict:**
- Zwiększanie tablicy gdy: `size > capacity × 0.55` (N=55, D=100)
- Zmniejszanie tablicy gdy: `size < capacity × 0.1375` (size × 4 × D < capacity × N)
- Implementacja: metoda `_rehash()` wywołująca `_new_data()`

**Dlaczego 0.55?**
Współczynnik zapełnienia 0.55 zamiast standardowego 0.7 zapewnia:
- Mniejszą liczbę kolizji
- Stabilną wydajność (~1-2 porównania)

---

## Dodatkowe możliwości

### Mapa klucz->wartość - **OBA SŁOWNIKI**

Słowniki przechowują pary `(klucz, wartość)` zamiast tylko kluczy:
```python
d = ChainHashDict()
d[5] = "hello"
print(d[5])  # "hello"
```

### Dowolne typy kluczy - **OBA SŁOWNIKI**

Obsługa dowolnych typów haszowalnych dzięki użyciu wbudowanej funkcji `hash()`:
```python
d = ChainHashDict()
d[1] = "int"           # klucz typu int
d["key"] = "str"       # klucz typu str
d[(1, 2)] = "tuple"    # klucz typu tuple
```

### Wyjątki - **OBA SŁOWNIKI**

Błędy komunikowane przez `KeyError` zgodnie ze standardem Python:
```python
d = ChainHashDict()
try:
    value = d[999]  # Rzuca KeyError
except KeyError:
    print("Klucz nie istnieje")
```

### Przeciążenie operatorów - **OBA SŁOWNIKI**

Zaimplementowane operatory:
- `__getitem__` - odczyt: `d[key]`
- `__setitem__` - zapis: `d[key] = value`
- `__delitem__` - usuwanie: `del d[key]`
- `__contains__` - sprawdzanie: `key in d`
- `__len__` - długość: `len(d)`

---

## Wykres

Wykres ilustrujący zależność:
**Liczba elementów → Średnia liczba porównań kluczy**

Metodologia:
1. Pusty słownik
2. Dodawanie elementów o losowych kluczach (bez duplikatów)
3. Wyszukiwanie losowych kluczy i pomiar porównań
4. Uśrednianie z 20 wyszukiwań (`num_searches_per_sample=20`)
5. Max 100,000 elementów

Funkcja: `generate_comparison_graphs()`

---

## Kluczowe decyzje projektowe

### 1. Load factor = 0.55 (zamiast 0.7)

**Uzasadnienie:**
- Wartość 0.55 zapewnia lepszą wydajność
- Stabilne 1-2 porównania bez skoków

### 2. Uśrednianie z 20 wyszukiwań

**Uzasadnienie:**
- Zmniejsza losową zmienność wyników
- Daje bardziej czytelne wykresy

### 3. Step = 50 w wykresie

**Uzasadnienie:**
- Rysowanie co 50-tego punktu
- Wykres jest czytelny i szybko się generuje
- Nadal pokazuje wszystkie ważne trendy