from enum import Enum, auto
from typing import Any, Iterator, Tuple, Optional
import random
import matplotlib.pyplot as plt


class ChainHashDict:
    """
    Słownik implementujący mapę klucz->wartość z użyciem haszowania
    i metody łańcuchowej rozwiązywania kolizji.

    Obsługuje rehaszowanie dla utrzymania stałej złożoności czasowej operacji.
    """

    # Stałe dla rehaszowania
    MAX_LOAD_FACTOR = 2.0  # Maksymalna średnia długość łańcucha
    MIN_LOAD_FACTOR = 0.5  # Minimalna średnia długość łańcucha (dla zmniejszania)
    INITIAL_CAPACITY = 8  # Początkowa pojemność tablicy

    def __init__(self, initial_capacity: int = None):
        """
        Inicjalizuje pusty słownik.

        Args:
            initial_capacity: Początkowa liczba łańcuchów (domyślnie INITIAL_CAPACITY)
        """
        if initial_capacity is None:
            initial_capacity = self.INITIAL_CAPACITY

        self._data = [[] for _ in range(initial_capacity)] # _data to buckety
        self._size = 0  # Liczba elementów w słowniku
        self._comparison_count = 0  # Licznik porównań (do wykresów)

    def _hash(self, key: Any) -> int:
        """
        Oblicza indeks w tablicy dla danego klucza.

        Args:
            key: Klucz do zhaszowania

        Returns:
            Indeks w tablicy self._data
        """
        return hash(key) % len(self._data)

    def _find_index(self, key: Any) -> Tuple[int, int]:
        """
        Metoda pomocnicza zwracająca parę indeksów wskazujących kolejno:
        1. tablicę w której może znajdować się element o kluczu key
        2. miejsce w tej tablicy, pod którym ten element się znajduje
           (lub -1 gdy go tam nie ma; więc nie ma go w słowniku)

        Args:
            key: Szukany klucz

        Returns:
            Para (h, i) gdzie:
            - h: indeks łańcucha w tablicy
            - i: indeks w łańcuchu (lub -1 jeśli nie znaleziono)
        """
        h = self._hash(key)
        for i in range(len(self._data[h])):
            self._comparison_count += 1
            if self._data[h][i][0] == key:  # [0] wyciąga klucz z pary (key, value)
                return h, i
        return h, -1

    def find(self, key: Any) -> Any:
        """
        Wyszukuje wartość dla danego klucza.

        Args:
            key: Szukany klucz

        Returns:
            Wartość przypisana do klucza

        Raises:
            KeyError: Jeśli klucz nie istnieje w słowniku
        """
        h, i = self._find_index(key)

        if i == -1:
            raise KeyError(key)

        return self._data[h][i][1]  # [1] wyciąga wartość z pary (key, value)

    def _new_data(self, new_size: int) -> list:
        """
        Metoda pomocnicza tworząca i zwracająca nową tablicę new_size
        tablic, do której przepisuje zawartość całego słownika.

        Args:
            new_size: Nowa pojemność tablicy (liczba łańcuchów)

        Returns:
            Nowa tablica z przepisanymi elementami
        """
        r = [[] for _ in range(new_size)]  # tablica new_size pustych tablic

        for tab in self._data:
            for e in tab:
                # dodaj e na koniec r[hash(key(e)) % |r|]
                key = e[0]  # key(e) - wyciągnięcie klucza z elementu
                h = hash(key) % len(r)
                r[h].append(e)

        return r

    def _rehash(self, new_capacity: int):
        """
        Przepisuje wszystkie elementy do nowej tablicy o podanej pojemności.

        Args:
            new_capacity: Nowa pojemność tablicy
        """
        self._data = self._new_data(new_capacity)

    def insert(self, key: Any, value: Any):
        """
        Wstawia parę klucz-wartość do słownika.
        Jeśli klucz już istnieje, nadpisuje wartość.

        Args:
            key: Klucz (musi być haszowalny)
            value: Wartość do przechowania

        Raises:
            TypeError: Jeśli klucz nie jest haszowalny
        """
        try:
            h, i = self._find_index(key)
        except TypeError:
            raise TypeError(f"unhashable type: '{type(key).__name__}'")

        if i == -1:
            # Klucz nie istnieje - dodajemy na koniec łańcucha
            self._data[h].append((key, value))
            self._size += 1

            # Sprawdzamy czy potrzebne jest rehaszowanie
            # if liczba_elementów > liczba_bucketów * maksymalna_średnia_długość_łańcucha
            if self._size > len(self._data) * self.MAX_LOAD_FACTOR: # len od _data to liczba bucketów
                self._rehash(2 * len(self._data))
        else:
            # Klucz już istnieje - nadpisujemy wartość
            self._data[h][i] = (key, value)

    def delete(self, key: Any):
        """
        Usuwa parę klucz-wartość ze słownika.

        Args:
            key: Klucz do usunięcia

        Raises:
            KeyError: Jeśli klucz nie istnieje w słowniku
        """
        h, i = self._find_index(key)

        if i == -1:
            raise KeyError(key)

        # Nadpisujemy usuwany element ostatnim i usuwamy ostatni
        self._data[h][i] = self._data[h][-1]
        self._data[h].pop()
        self._size -= 1

        # Sprawdzamy czy potrzebne jest zmniejszenie tablicy
        if (len(self._data) > self.INITIAL_CAPACITY and
                self._size < len(self._data) * self.MIN_LOAD_FACTOR): # max jest 2 a min 0.5 czyli 4 razy mniejsze
            self._rehash(len(self._data) // 2)

    # Przeciążone operatory

    def __getitem__(self, key: Any) -> Any:
        """Operator [] do odczytu: dict[key]"""
        return self.find(key)

    def __setitem__(self, key: Any, value: Any):
        """Operator [] do zapisu: dict[key] = value"""
        self.insert(key, value)

    def __delitem__(self, key: Any):
        """Operator del: del dict[key]""" # del
        self.delete(key)

    def __contains__(self, key: Any) -> bool: # in
        """Operator in: key in dict"""
        try:
            self.find(key)
            return True
        except KeyError:
            return False

    def __len__(self) -> int: # len
        """Operator len: len(dict)"""
        return self._size

    def reset_comparison_count(self):
        """Resetuje licznik porównań"""
        self._comparison_count = 0

    def get_comparison_count(self) -> int:
        """Zwraca liczbę wykonanych porównań od ostatniego resetu"""
        return self._comparison_count


class Marker(Enum):
    """Znaczniki dla pustych i usuniętych komórek"""
    Empty = auto()
    Deleted = auto()


class OpenAddressDict:
    """
    Słownik implementujący mapę klucz->wartość z użyciem haszowania
    i adresowania otwartego liniowego do rozwiązywania kolizji.

    Obsługuje rehaszowanie dla utrzymania stałej złożoności czasowej operacji.
    """

    # Stałe dla rehaszowania
    # Zmieniłem na 6 bo były spore skoki na 0,7
    N = 55  # Licznik współczynnika zapełnienia
    D = 100  # Mianownik współczynnika zapełnienia (N/D = 0.7 max load factor)
    INITIAL_CAPACITY = 8  # Początkowa pojemność tablicy


    def __init__(self, initial_capacity: int = None):
        """
        Inicjalizuje pusty słownik.

        Args:
            initial_capacity: Początkowa pojemność tablicy (domyślnie INITIAL_CAPACITY)
        """
        if initial_capacity is None:
            initial_capacity = self.INITIAL_CAPACITY

        self._data = [Marker.Empty] * initial_capacity
        self._size = 0  # Liczba elementów w słowniku
        self._deleted_count = 0  # Liczba usuniętych elementów (znaczniki Deleted)
        self._comparison_count = 0  # Licznik porównań (do wykresów)

    def _hash(self, key: Any, i: int = 0) -> int:
        """
        Oblicza indeks w tablicy dla danego klucza i numeru próby.
        Używa adresowania liniowego: h(k, i) = (hash(k) + i) mod m

        Args:
            key: Klucz do zhaszowania
            i: Numer próby (0, 1, 2, ...)

        Returns:
            Indeks w tablicy self._data
        """
        return (hash(key) + i) % len(self._data)

    def _scan_for(self, key: Any) -> int:
        """
        Metoda pomocnicza zwracająca indeks elementu o kluczu k albo,
        gdy nie ma takiego indeksu, indeks pierwszej skasowanej lub pustej
        komórki albo, gdy nie ma też takiej komórki, -1.

        Args:
            key: Szukany klucz (odpowiednik 'k' z pseudokodu)

        Returns:
            - indeks gdzie jest klucz, lub
            - indeks pierwszej skasowanej komórki (d), lub
            - indeks pustej komórki (i), lub
            - -1 jeśli nie znaleziono
        """
        # f ← h(k) % |data| // pierwszy indeks
        f = self._hash(key, 0)

        # s ← δ(k) // krok; 1 dla adresowania liniowego
        s = 1  # adresowanie liniowe

        # d ← -1 // indeks pierwszej skasowanej komórki
        d = -1

        # i ← f
        i = f

        # while not empty(i):
        while self._data[i] is not Marker.Empty:
            # if deleted(i):
            if self._data[i] is Marker.Deleted:
                # if d = -1: d ← i
                if d == -1:
                    d = i
            # else if key(data[i]) = k: return i
            else:
                self._comparison_count += 1
                if self._data[i][0] == key:  # key(data[i]) = k
                    return i

            # i ← (i + s) % |data|
            i = (i + s) % len(self._data)

            # if i = f: // przeszliśmy całą tablicę
            if i == f:
                # return d
                return d

        # if d ≠ -1: return d
        if d != -1:
            return d

        # return i
        return i

    def find(self, key: Any) -> Any:
        """
        Wyszukuje wartość dla danego klucza.

        Args:
            key: Szukany klucz

        Returns:
            Wartość przypisana do klucza

        Raises:
            KeyError: Jeśli klucz nie istnieje w słowniku
        """
        # i ← scan_for(k)
        i = self._scan_for(key)

        # if i = -1 or empty(i) or deleted(i):
        if i == -1 or self._data[i] is Marker.Empty or self._data[i] is Marker.Deleted:
            raise KeyError(key)

        # return data[i]
        return self._data[i][1]

    def _new_data(self, new_size: int) -> list:
        """
        Metoda pomocnicza tworząca i zwracającą nową tablicę new_size elementów,
        do której przepisuje zawartość całego słownika.
        """
        # r ← tablica new_size elementów, wszystkie komórki oznaczone jako puste
        r = [Marker.Empty] * new_size

        # for src_i ← 0, 1, ..., |data|-1:
        for src_i in range(len(self._data)):
            # if not empty(src_i) and not deleted(src_i):
            if self._data[src_i] is not Marker.Empty and self._data[src_i] is not Marker.Deleted:
                # k ← key(data[src_i])
                k = self._data[src_i][0]

                # i ← h(k) % |r| // pierwszy indeks
                i = (hash(k) + 0) % len(r)

                # s ← δ(k) // 1 dla adresowania liniowego
                s = 1

                # while komórka r[i] nie jest pusta:
                while r[i] is not Marker.Empty:
                    # i ← (i + s) % |r|
                    i = (i + s) % len(r)

                # r[i] ← data[src_i]
                r[i] = self._data[src_i]

        # return r
        return r

    def _rehash(self, new_capacity: int):
        """
        Przepisuje wszystkie elementy do nowej tablicy o podanej pojemności.

        Args:
            new_capacity: Nowa pojemność tablicy
        """
        self._data = self._new_data(new_capacity)
        self._deleted_count = 0


    def insert(self, key: Any, value: Any):
        """Wstawia element e lub nadpisuje element o kluczu key(e)."""
        try:
            # i ← scan_for(key(e))
            i = self._scan_for(key)
        except TypeError:
            raise TypeError(f"unhashable type: '{type(key).__name__}'")

        # if empty(i) or deleted(i): // wstawianie
        if self._data[i] is Marker.Empty or self._data[i] is Marker.Deleted:
            # data[i] ← e
            self._data[i] = (key, value)

            # size ← size + 1
            self._size += 1

            # if size * D > |data| * N:
            if self._size * self.D > len(self._data) * self.N:
                # data ← new_data(2*|data|)
                self._rehash(2 * len(self._data)) # rehash wywołuje new_data

        # else: // nadpisanie elementu:
        else:
            # data[i] ← e
            self._data[i] = (key, value)

    def delete(self, key: Any):
        """Usuwa element o kluczu k."""
        # i ← scan_for(k)
        i = self._scan_for(key)

        # if not empty(i) and not deleted(i):
        if self._data[i] is not Marker.Empty and self._data[i] is not Marker.Deleted:
            # oznacz i-tą komórkę data jako skasowaną
            self._data[i] = Marker.Deleted

            # size ← size - 1
            self._size -= 1
            self._deleted_count += 1

            # if |data| > 1 and size*4*D < |data|*N:
            if len(self._data) > 1 and self._size * 4 * self.D < len(self._data) * self.N:
                # data ← new_data(|data|/2)
                self._rehash(len(self._data) // 2) # rehash wywołuje new_data

    # Przeciążone operatory

    def __getitem__(self, key: Any) -> Any:
        """Operator [] do odczytu: dict[key]"""
        return self.find(key)

    def __setitem__(self, key: Any, value: Any):
        """Operator [] do zapisu: dict[key] = value"""
        self.insert(key, value)

    def __delitem__(self, key: Any):
        """Operator del: del dict[key]"""
        self.delete(key)

    def __contains__(self, key: Any) -> bool:
        """Operator in: key in dict"""
        try:
            self.find(key)
            return True
        except KeyError:
            return False

    def __len__(self) -> int:
        """Operator len: len(dict)"""
        return self._size

    def reset_comparison_count(self):
        """Resetuje licznik porównań"""
        self._comparison_count = 0

    def get_comparison_count(self) -> int:
        """Zwraca liczbę wykonanych porównań od ostatniego resetu"""
        return self._comparison_count

    def _debug_info(self) -> str:
        """Zwraca informacje diagnostyczne o stanie tablicy"""
        return (f"Pojemność: {len(self._data)}, "
                f"Elementy: {self._size}, "
                f"Usunięte: {self._deleted_count}, "
                f"Load factor: {(self._size + self._deleted_count) / len(self._data):.2f}")


def generate_comparison_graphs(max_elements: int = 100000,
                               num_searches_per_sample: int = 20):
    print("=" * 70)
    print("GENEROWANIE WYKRESÓW PORÓWNAWCZYCH")
    print("=" * 70)
    print()

    chain_data = {"elements": [], "comparisons": []}
    open_data = {"elements": [], "comparisons": []}

    print("1. Generowanie danych dla metody łańcuchowej...")
    # 1. Utwórz pusty słownik
    chain_dict = ChainHashDict()

    for n in range(1, max_elements + 1): # n = 1, 2, 3, ..., 100000

        # Losuj klucz do skutku (dopóki nie znajdziesz wolnego)
        while True:
            new_key = random.randint(0, 1000000) # Losuj z dużego zakresu
            if new_key not in chain_dict:
                chain_dict[new_key] = f"value_{n}"
                break

        total_comparisons = 0
        for _ in range(num_searches_per_sample): # 10 kluczy zamiast 1
            search_key = random.randint(0, 1000000) # Losowy klucz
            chain_dict.reset_comparison_count()  # Wyzeruj licznik
            try:
                _ = chain_dict.find(search_key)
            except KeyError:
                pass
            total_comparisons += chain_dict.get_comparison_count() # dodanie porównań

        avg_comparisons = total_comparisons / num_searches_per_sample # średnia z 10 wyszukań

        # Zapisanie punktu(x, y):
        chain_data["elements"].append(n)  # x = liczba elementów
        chain_data["comparisons"].append(avg_comparisons) # y = średnia porównań

        if n % 1000 == 0:
            print(f"   n = {n:6d}, średnia = {avg_comparisons:.2f}")

    print()
    print("2. Generowanie danych dla adresowania otwartego...")
    open_dict = OpenAddressDict()

    for n in range(1, max_elements + 1):
        while True:
            new_key = random.randint(0, 1000000)
            if new_key not in open_dict:
                open_dict[new_key] = f"value_{n}"
                break

        total_comparisons = 0
        for _ in range(num_searches_per_sample):
            search_key = random.randint(0, 1000000)
            open_dict.reset_comparison_count()
            try:
                _ = open_dict.find(search_key)
            except KeyError:
                pass
            total_comparisons += open_dict.get_comparison_count()

        avg_comparisons = total_comparisons / num_searches_per_sample
        open_data["elements"].append(n)
        open_data["comparisons"].append(avg_comparisons)

        if n % 1000 == 0:
            #print(f"   n = {n:6d}, średnia = {avg_comparisons:.2f}")
            print(f"n={n:6d}, avg={avg_comparisons:.2f}, "
                  f"capacity={len(open_dict._data)}, "
                  f"size={open_dict._size}, "
                  f"deleted={open_dict._deleted_count}, "
                  f"load={open_dict._size / len(open_dict._data):.2f}")

    print()

    # Bierzemy co 50-ty punkt
    step = 50
    chain_x = chain_data["elements"][::step]
    chain_y = chain_data["comparisons"][::step]
    open_x = open_data["elements"][::step]
    open_y = open_data["comparisons"][::step]

    plt.figure(figsize=(12, 6))
    plt.plot(chain_x, chain_y, 'b-', linewidth=1, label='Metoda łańcuchowa')
    plt.plot(open_x, open_y, 'r-', linewidth=1, label='Adresowanie otwarte')
    plt.xlabel('Liczba elementów w słowniku', fontsize=12)
    plt.ylabel('Średnia liczba porównań kluczy', fontsize=12)
    plt.title('Porównanie metod haszowania', fontsize=14)
    plt.grid(True, alpha=0.3)
    plt.legend(fontsize=11)
    plt.tight_layout()
    plt.show()
    print()


def test_both_implementations():
    """Testy obu implementacji"""
    print("=" * 70)
    print("TESTY POPRAWNOŚCI OBU IMPLEMENTACJI")
    print("=" * 70)
    print()

    for dict_class, name in [(ChainHashDict, "ChainHashDict"),
                             (OpenAddressDict, "OpenAddressDict")]:
        print(f"Testowanie {name}:")

        print("  Test 1: Podstawowe operacje ")
        d = dict_class() # tworzenie słownika
        d[1] = "a" # __setitem__
        d[2] = "b"
        d[3] = "c"
        assert len(d) == 3 # __len__
        assert d[1] == "a" # __getitem__
        assert 1 in d # __contains__
        assert 4 not in d # __contains__

        print("  Test 2: Nadpisywanie... ")
        d[1] = "A"
        assert d[1] == "A"
        assert len(d) == 3 # powinien sie nie zmienić nadal mieć 3

        print("  Test 3: Usuwanie... ")
        del d[2] # __delitem__
        assert len(d) == 2 # powinno już 2 być
        assert 2 not in d # klucza o 2 powinno już nie być

        print("  Test 4: Rehaszowanie... ")
        d = dict_class(initial_capacity=2) # tylko 2 miejsca
        for i in range(50):
            d[i] = i * 2 # wartości od 0 do 98, co 2 (0, 2, 4...)
        assert len(d) == 50 # czy wszystkie 50 elementów zostało dodanych
        for i in range(50):
            assert d[i] == i * 2 # sprawdza czy wartości są poprawne dla każdego klucza od 0 do 49

        print("  Test 5: Różne typy kluczy... ")
        d = dict_class() # znowu pusty
        d[1] = "int"
        d["key"] = "str"
        d[(1, 2)] = "tuple"
        # czy można odczytać wartości dla różnych typów kluczy
        assert d[1] == "int"
        assert d["key"] == "str"
        assert d[(1, 2)] == "tuple"

        print()

    print("Wszystkie testy przeszły pomyślnie!")
    print()


if __name__ == "__main__":
    # Testy
    test_both_implementations()

    # Generowanie wykresów
    generate_comparison_graphs(
        max_elements=100000,
        num_searches_per_sample=20
    )