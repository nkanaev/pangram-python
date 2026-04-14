import sys
import time
from typing import Annotated, Callable, Self

from pangram_naive import Profile, NUMBER_WORDS, initial_text_constants, number_profiles, List16, List26

import numba
import numpy as np


# Profile.letters = "efghilnorstuvwxy"
# Indices within profile arr:
#   e=0, f=1, g=2, h=3, i=4, l=5, n=6, o=7, r=8, s=9, t=10, u=11, v=12, w=13, x=14, y=15
#
# Variable letters (LETTER_RANGES_INCLUSIVE keys): e,f,h,i,n,o,r,s,t,u,v,w
# Their profile arr indices:                        0,1,3,4,6,7,8,9,10,11,12,13

@numba.jit
def _pangram_machine_jit(
    sumprofile_initial: np.ndarray,  # (16,) int64
    profiles_arr: np.ndarray,        # (51, 16) int64
    solutions_buf: np.ndarray,       # (MAX_SOL, 16) int64
) -> tuple:
    n_solutions = np.uint8(0)
    num_iterations = np.uint64(0)

    # ps[k] = partial sum after adding k variable-letter profiles.
    # 13 levels: 0 (initial) + 12 variable letters (e,f,h,i,n,o,r,s,t,u,v,w).
    # ps = np.empty((13, 16), dtype=np.uint8)
    # ps[0] = sumprofile_initial

    for e in range(25, 33):
        sp = sumprofile_initial + profiles_arr[e]
        for f in range(4, 10):
            sp += profiles_arr[f]
            for h in range(3, 9):
                sp += profiles_arr[h]
                for i in range(8, 15):
                    sp += profiles_arr[i]
                    for n in range(17, 24):
                        sp += profiles_arr[n]
                        for o in range(12, 18):
                            sp += profiles_arr[o]
                            for r in range(3, 9):
                                sp += profiles_arr[r]
                                for s in range(24, 31):
                                    sp += profiles_arr[s]
                                    for t in range(18, 25):
                                        sp += profiles_arr[t]
                                        for u in range(1, 7):
                                            sp += profiles_arr[u]
                                            for v in range(3, 9):
                                                sp += profiles_arr[v]
                                                for w in range(7, 14):
                                                    num_iterations += 1
                                                    sp += profiles_arr[w]

                                                    # Detect g=idx2, l=idx5, x=idx14, y=idx15
                                                    detected_g = sp[2]
                                                    if detected_g < 2 or detected_g > 7 or detected_g == 6:
                                                        continue

                                                    detected_l = sp[5]
                                                    if detected_l > 4:
                                                        continue

                                                    detected_x = sp[14]
                                                    if detected_x > 5:
                                                        continue

                                                    detected_y = sp[15]
                                                    if detected_y < 3 or detected_y > 5:
                                                        continue

                                                    sp = (sp
                                                           + profiles_arr[detected_g]
                                                           + profiles_arr[detected_l]
                                                           + profiles_arr[detected_x]
                                                           + profiles_arr[detected_y])
                                                    
                                                    if (sp[0] == e and sp[1] == f and sp[3] == h and
                                                            sp[4] == i and sp[6] == n and sp[7] == o and
                                                            sp[8] == r and sp[9] == s and sp[10] == t and
                                                            sp[11] == u and sp[12] == v and sp[13] == w):
                                                        solutions_buf[n_solutions] = sp
                                                        n_solutions += 1

    return num_iterations, n_solutions


def pangram_machine(
    initial_constants: List26,
    profiles: list[Profile],
) -> int:
    profiles_arr = np.array([p.arr for p in profiles], dtype=np.uint8)
    sumprofile_initial = np.array(Profile.from_(initial_constants).arr, dtype=np.uint8)
    solutions_buf = np.zeros((1000, 16), dtype=np.uint8)

    num_iterations, n_solutions = _pangram_machine_jit(
        sumprofile_initial, profiles_arr, solutions_buf
    )

    print(n_solutions)
    for idx in range(int(n_solutions)):
        p = Profile()
        p.arr = solutions_buf[idx].tolist()
        print("EUREKA!", p.with_(initial_constants))
        sys.stdout.flush()

    return int(num_iterations)


def main():
    profiles = number_profiles()
    initial_constants = initial_text_constants("This autogram contains and", profiles)
    time_started = time.perf_counter()
    num_iterations = pangram_machine(initial_constants, profiles)
    time_taken = time.perf_counter() - time_started
    megahertz = num_iterations / time_taken / 1_000_000
    print(f"Finished {num_iterations} iterations in {time_taken} seconds which is equivalent to {megahertz} MHz.")


if __name__ == "__main__":
    main()
