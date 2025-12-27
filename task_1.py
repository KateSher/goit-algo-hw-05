class HashTable:
    def __init__(self, size: int):
        self.size = size
        self.table: list[list[list[object]]] = [[] for _ in range(self.size)]

    def hash_function(self, key) -> int:
        return hash(key) % self.size

    def insert(self, key, value) -> bool:
        idx = self.hash_function(key)

        # якщо ключ уже є в бакеті — оновлюємо значення
        for pair in self.table[idx]:
            if pair[0] == key:
                pair[1] = value
                return True

        # інакше додаємо нову пару
        self.table[idx].append([key, value])
        return True

    def get(self, key):
        idx = self.hash_function(key)
        for pair in self.table[idx]:
            if pair[0] == key:
                return pair[1]
        return None

    def delete(self, key) -> bool:
        idx = self.hash_function(key)

        # шукаємо ключ у бакеті та видаляємо пару
        bucket = self.table[idx]
        for i, pair in enumerate(bucket):
            if pair[0] == key:
                del bucket[i]
                return True

        return False


# Тестуємо:
H = HashTable(5)
H.insert("apple", 10)
H.insert("orange", 20)
H.insert("banana", 30)

print(H.get("apple"))      # 10
print(H.delete("orange"))  # True
print(H.get("orange"))     # None
print(H.delete("grape"))   # False