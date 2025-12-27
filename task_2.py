from typing import List, Optional, Tuple


def binary_search_upper_bound(a: List[float], x: float) -> Tuple[int, Optional[float]]:
    # Повертає (кількість ітерацій, upper_bound),
    # де upper_bound — найменший елемент >= x (або None, якщо такого немає)

    left, right = 0, len(a) - 1
    iters = 0
    ans_idx: Optional[int] = None

    while left <= right:
        iters += 1
        mid = (left + right) // 2

        if a[mid] >= x:
            ans_idx = mid
            right = mid - 1
        else:
            left = mid + 1

    return iters, (a[ans_idx] if ans_idx is not None else None)


def main() -> None:
    arr = [0.5, 1.2, 2.0, 2.0, 3.75, 4.1, 10.0]

    tests = [2.0, 2.1, 0.1, 10.0, 10.5]
    for x in tests:
        iters, ub = binary_search_upper_bound(arr, x)
        print(f"Значення: {x} | Ітерацій: {iters} | Верхня межа: {ub}")


if __name__ == "__main__":
    main()