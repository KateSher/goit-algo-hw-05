import timeit
from statistics import median
from pathlib import Path


def boyer_moore_search(text: str, pattern: str) -> int:
    # Пошук Боєра–Мура (Boyer–Moore)
    m = len(pattern)
    n = len(text)
    if m == 0:
        return 0
    if m > n:
        return -1

    last = {}
    for i, ch in enumerate(pattern):
        last[ch] = i

    i = m - 1
    j = m - 1

    while i < n:
        if text[i] == pattern[j]:
            if j == 0:
                return i
            i -= 1
            j -= 1
        else:
            li = last.get(text[i], -1)
            i += m - min(j, li + 1)
            j = m - 1

    return -1


def kmp_search(text: str, pattern: str) -> int:
    # Пошук Кнута–Морріса–Пратта (KMP)
    m = len(pattern)
    n = len(text)
    if m == 0:
        return 0
    if m > n:
        return -1

    lps = [0] * m
    k = 0
    i = 1
    while i < m:
        if pattern[i] == pattern[k]:
            k += 1
            lps[i] = k
            i += 1
        elif k != 0:
            k = lps[k - 1]
        else:
            lps[i] = 0
            i += 1

    i = 0
    j = 0
    while i < n:
        if text[i] == pattern[j]:
            i += 1
            j += 1
            if j == m:
                return i - m
        elif j != 0:
            j = lps[j - 1]
        else:
            i += 1

    return -1


def rabin_karp_search(text: str, pattern: str) -> int:
    # Пошук Рабіна–Карпа (Rabin–Karp)
    m = len(pattern)
    n = len(text)
    if m == 0:
        return 0
    if m > n:
        return -1

    base = 256
    mod = 1_000_000_007

    high = 1
    for _ in range(m - 1):
        high = (high * base) % mod

    ph = 0
    th = 0
    for i in range(m):
        ph = (ph * base + ord(pattern[i])) % mod
        th = (th * base + ord(text[i])) % mod

    for i in range(n - m + 1):
        if ph == th:
            if text[i : i + m] == pattern:
                return i
        if i < n - m:
            th = (th - ord(text[i]) * high) % mod
            th = (th * base + ord(text[i + m])) % mod

    return -1


def pick_patterns(text: str, length: int = 40) -> tuple[str, str]:
    # Беремо підрядок з тексту (він точно існує), а "вигаданий" робимо так, щоб не існував
    if not text:
        return "", "✶✶✶"
    length = min(length, max(1, len(text) // 2))
    start = len(text) // 3
    if start + length > len(text):
        start = max(0, len(text) - length)
    real = text[start : start + length]
    fake = real + " ✶✶✶"
    return real, fake


def bench(search_fn, text: str, pattern: str, repeat: int) -> float:
    t = timeit.Timer(lambda: search_fn(text, pattern))
    return median(t.repeat(repeat=repeat, number=1))


def fmt_seconds(x: float) -> str:
    return f"{x:.6f}s"


def read_text_auto(path: Path) -> str:
    data = path.read_bytes()
    for enc in ("utf-8", "utf-8-sig", "cp1251", "cp866"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            pass
    return data.decode("utf-8", errors="replace")


def run_for_text(name: str, text: str, repeat: int) -> dict[str, float]:
    real, fake = pick_patterns(text)

    algos = [
        ("Boyer-Moore", boyer_moore_search),
        ("KMP", kmp_search),
        ("Rabin-Karp", rabin_karp_search),
    ]

    print(f"\nТекст: {name}")

    totals: dict[str, float] = {a: 0.0 for a, _ in algos}

    for label, pat in [("підрядок ІСНУЄ", real), ("підрядок ВИГАДАНИЙ", fake)]:
        print(f"\nВипадок: {label}")
        print(f"{'Алгоритм':<12} | {'Час':>10}")
        print("-" * 27)

        times: list[tuple[str, float]] = []
        for algo_name, fn in algos:
            tm = bench(fn, text, pat, repeat)

            # мінімальна перевірка коректності (поза заміром часу)
            idx = fn(text, pat)
            should_exist = (label == "підрядок ІСНУЄ")
            if should_exist and idx == -1:
                raise RuntimeError(f"Алгоритм {algo_name} не знайшов існуючий підрядок у {name}")
            if (not should_exist) and idx != -1:
                raise RuntimeError(f"Алгоритм {algo_name} знайшов 'вигаданий' підрядок у {name}")

            times.append((algo_name, tm))
            totals[algo_name] += tm

        for algo_name, tm in times:
            print(f"{algo_name:<12} | {fmt_seconds(tm):>10}")

        best_name, best_time = min(times, key=lambda x: x[1])
        tag = "існує" if "ІСНУЄ" in label else "вигаданий"
        print(f"[✓] Найшвидший ({tag}): {best_name} ({fmt_seconds(best_time)})")

    best_total_name, best_total = min(totals.items(), key=lambda x: x[1])
    print(f"\n[✓] Найшвидший для тексту загалом: {best_total_name} (сума: {fmt_seconds(best_total)})")

    return totals


def main() -> None:
    repeat = 5
    files = ["стаття 1.txt", "стаття 2.txt"]

    print("Порівняння пошуку підрядка (median, timeit)")
    print("-" * 78)
    print(f"[i] repeat = {repeat}")
    print("-" * 78)

    grand: dict[str, float] = {"Boyer-Moore": 0.0, "KMP": 0.0, "Rabin-Karp": 0.0}

    for fname in files:
        path = Path(fname)
        if not path.exists():
            print(f"\n[!] Файл не знайдено: {fname}")
            continue

        text = read_text_auto(path)

        totals = run_for_text(fname, text, repeat)
        for k in grand:
            grand[k] += totals[k]

    if any(v > 0 for v in grand.values()):
        print("\n" + "=" * 78)
        best_name, best_total = min(grand.items(), key=lambda x: x[1])
        print(f"[✓] Найшвидший загалом (2 тексти, 2 випадки): {best_name} (сума: {fmt_seconds(best_total)})")
        print("=" * 78)


if __name__ == "__main__":
    main()