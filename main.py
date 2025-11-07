import math
import time
from dataclasses import dataclass
from typing import List
import numpy as np


start_time = time.perf_counter()

javob = open('javob.txt','w',encoding='utf-8')


def calculate_gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a

@dataclass
class CombinedResult:
    c1: int  # i
    c2: int  # j
    c2_prime: int  # k
    c3: int  # l
    P: int
    Q: int
    gamma: int
    Z1: int
    Z2: int
    Z2p: int
    Z3: int
    num2_value: float

    def get_z_sum(self) -> int:
        return self.Z1 + self.Z2 + self.Z2p + self.Z3

def compare_combinations(comb: CombinedResult) -> tuple:
    z_sum = comb.get_z_sum()
    p_plus_q = comb.P + comb.Q
    ratio_diff = abs(comb.P / comb.Q - 1.0) if comb.Q != 0 else float('inf')
    return (z_sum, p_plus_q, ratio_diff)

def print_separator(value: float):
    javob.write("####################\n")
    javob.write(f"{value:.1f}\n")
    javob.write("####################\n")

def main():
    solution_found = False
    START_N = 900
    END_N = 1900

    Z_MIN_REQUIRED = 17
    K_SATELLITES = 3
    C3_C2PRIME_MIN = 2.3
    C3_C2PRIME_MAX = 10.0

    for N in range(START_N, END_N + 1):
        num2 = N / 100.0
        print_separator(num2)
        current_results: List[CombinedResult] = []

        javob.write(f" Searching for i_{{1,3}}^{{(H)}} = {num2}\n")

        # 🔥 Asosiy tezlashtirish: j, k, l → i ni hisoblab topish
        for j in range(1, 51):        # c2
            for k in range(1, 51):    # c2'
                # l ni cheklash: 2.3 < l/k < 10.0  →  l ∈ (2.3k, 10k)
                l_min = int(math.floor(2.3 * k)) + 1
                l_max = min(50, int(math.floor(10.0 * k - 1e-9)))
                if l_min > 50:
                    continue
                l_min = max(l_min, 1)
                l_max = max(l_min, l_max)

                for l in range(l_min, l_max + 1):
                    # j * l * 100 == N * i * k   →   i = (j * l * 100) / (N * k)
                    numerator = j * l * 100
                    denominator = N * k

                    if numerator % denominator != 0:
                        continue
                    i = numerator // denominator
                    if not (1 <= i <= 50):
                        continue

                    # ✅ Shart bajarildi: (j/i)*(l/k) = N/100 = num2

                    P_candidate = l - k
                    Q_candidate = i + j

                    gcd_val = calculate_gcd(abs(P_candidate), abs(Q_candidate)) or 1
                    P_val = P_candidate // gcd_val
                    Q_val = Q_candidate // gcd_val

                    Z1_temp = i * P_val
                    Z2_temp = j * P_val
                    Z2p_temp = k * Q_val
                    Z3_temp = l * Q_val

                    min_temp = min(Z1_temp, Z2_temp, Z2p_temp, Z3_temp)
                    if min_temp <= 0:
                        continue

                    gamma = 1
                    while min_temp * gamma < Z_MIN_REQUIRED:
                        gamma += 1

                    Z1 = Z1_temp * gamma
                    Z2 = Z2_temp * gamma
                    Z2p = Z2p_temp * gamma
                    Z3 = Z3_temp * gamma

                    if Z1 + Z2 != Z3 - Z2p:
                        continue
                    if (Z1 + Z3) % K_SATELLITES != 0:
                        continue

                    comb = CombinedResult(
                        c1=i, c2=j, c2_prime=k, c3=l,
                        P=P_val, Q=Q_val,
                        gamma=gamma,
                        Z1=Z1, Z2=Z2, Z2p=Z2p, Z3=Z3,
                        num2_value=num2
                    )
                    current_results.append(comb)

        javob.write(f" Found {len(current_results)} valid C combinations\n")

        if current_results:
            solution_found = True
            current_results.sort(key=compare_combinations)
            all_combinations = current_results[:]  # faqat joriy natijalar kerak

            javob.write(" SOLUTIONS FOUND! Stopping search.\n")
            javob.write(f" SORTED RESULTS for num2={num2} (by Z sum, then P+Q, then P/Q):\n")
            javob.write("========================================\n")

            for idx, comb in enumerate(current_results, 1):
                z_sum = comb.get_z_sum()
                javob.write(f" SOLUTION #{idx} (Z_sum = {z_sum})\n")
                javob.write(f" C: [{comb.c1}, {comb.c2}, {comb.c2_prime}, {comb.c3}]\n")
                javob.write(f" C2/C1 = {comb.c2/comb.c1:.5f}, C3/C2' = {comb.c3/comb.c2_prime:.5f}\n")
                javob.write(f" P={comb.P}, Q={comb.Q}, P+Q={comb.P + comb.Q}, P/Q={comb.P/comb.Q:.3f}\n")
                javob.write(f" v={comb.gamma}\n")
                javob.write(f" Z: [{comb.Z1}, {comb.Z2}, {comb.Z2p}, {comb.Z3}]\n")
                javob.write(f" Z sum: {z_sum}\n")
                javob.write(f" Soosnost: {comb.Z1} + {comb.Z2} = {comb.Z3} - {comb.Z2p} ({comb.Z1 + comb.Z2} = {comb.Z3 - comb.Z2p})\n")
                javob.write(f" Sborka: ({comb.Z1} + {comb.Z3}) / {K_SATELLITES} = {(comb.Z1 + comb.Z3) // K_SATELLITES}\n")
                calculated_i = (comb.Z2 * comb.Z3) / (comb.Z1 * comb.Z2p)
                javob.write(f" i_{{1,3}}^{{(H)}}: {calculated_i:.6f} (target: {num2})\n")
                javob.write("----------------------------------------\n")

            javob.write(f" TOTAL {len(current_results)} SORTED SOLUTIONS FOUND for num2={num2}\n")

            all_combinations.sort(key=compare_combinations)
            javob.write("\n\n========================================\n")
            javob.write("ALL FOUND COMBINATIONS SORTED (by Z sum, then P+Q, then P/Q):\n")
            javob.write("========================================\n")

            for idx, comb in enumerate(all_combinations, 1):
                z_sum = comb.get_z_sum()
                javob.write(f"Rank {idx}: Z_sum={z_sum} | "
                      f"C_2' = {comb.c1}, C_3 = {comb.c2}, C_3' = {comb.c2_prime}, C_4 = {comb.c3} | "
                      f"P={comb.P}, Q={comb.Q}, P+Q={comb.P + comb.Q} , P/Q={np.round(comb.P / comb.Q,2)} |"
                      f"Z1 = {comb.Z1}, Z2 = {comb.Z2}, Z2_ = {comb.Z2p}, Z3 = {comb.Z3} | "
                      f"v={comb.gamma}\n")

            best = all_combinations[0]
            javob.write("\n✨ BEST COMBINATION (Smallest Z sum):\n")
            javob.write(f"Z_sum = {best.get_z_sum()} | "
                  f"C_2'= {best.c1}, C_3 = {best.c2}, C_3' = {best.c2_prime}, C_4 = {best.c3} | "
                  f"P={best.P}, Q={best.Q} | "
                  f"Z:[{best.Z1},{best.Z2},{best.Z2p},{best.Z3}] | "
                  f"v={best.gamma}\n")

            break

        else:
            javob.write(f" X No solutions for num2={num2}\n")

    if not solution_found:
        javob.write(" X NO SOLUTIONS FOUND in range 9.0-19.0\n")
        javob.write(" Troubleshooting:\n")
        javob.write(" 1. C qiymatlar diapazonini oshirish (1-50 -> 1-100)\n")
        javob.write(" 2. num2 diapazonini kengaytirish\n")
        javob.write(" 3. C3/C2' chegaralarini bo'shatish\n")


if __name__ == "__main__":
    main()
    end_time = time.perf_counter()
    elapsed = end_time - start_time
    minutes = int(elapsed // 60)
    seconds = elapsed % 60
    javob.write("\n" + "="*50)
    javob.write(f"✅ Dastur yakunlandi. Ishlash vaqti: {minutes} daqiqa {seconds:.2f} soniya\n")
    javob.write("="*50)
    javob.close()