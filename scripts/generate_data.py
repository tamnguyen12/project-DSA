import os
import random

SEED = 2026
SIZES = [10_000, 100_000]
LOAI_MANG = ["random", "sorted", "reverse", "nearly_sorted", "duplicates"]


def tao_mang(n: int, loai: str, rd: random.Random) -> list[int]:
    if loai == "random":
        return [rd.randint(0, n * 10 - 1) for _ in range(n)]
    elif loai == "sorted":
        return list(range(n))
    elif loai == "reverse":
        return [n - i for i in range(n)]
    elif loai == "nearly_sorted":
        arr = list(range(n))
        swaps = max(1, n // 100)
        for _ in range(swaps):
            i = rd.randrange(n)
            j = max(0, min(n - 1, i + rd.randint(-10, 10)))
            arr[i], arr[j] = arr[j], arr[i]
        return arr
    elif loai == "duplicates":
        return [rd.randrange(20) for _ in range(n)]
    else:
        raise ValueError(f"Unknown distribution: {loai}")


def main() -> None:
    os.makedirs("data", exist_ok=True)
    for n in SIZES:
        for loai in LOAI_MANG:
            rd = random.Random(SEED + n)
            arr = tao_mang(n, loai, rd)
            path = os.path.join("data", f"{loai}_{n}.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(map(str, arr)) + "\n")
            print(f"Generated {path} ({len(arr)} items)")


if __name__ == "__main__":
    main()
