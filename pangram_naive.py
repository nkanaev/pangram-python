import itertools
import sys
import time
from typing import Annotated, Callable, Self

List26 = Annotated[list[int], "len=26"]
List16 = Annotated[list[int], "len=16"]

NUMBER_WORDS: list[str] = [
    "",
    "one",
    "two",
    "three",
    "four",
    "five",
    "six",
    "seven",
    "eight",
    "nine",
    "ten",
    "eleven",
    "twelve",
    "thirteen",
    "fourteen",
    "fifteen",
    "sixteen",
    "seventeen",
    "eighteen",
    "nineteen",
    "twenty",
    "twenty-one",
    "twenty-two",
    "twenty-three",
    "twenty-four",
    "twenty-five",
    "twenty-six",
    "twenty-seven",
    "twenty-eight",
    "twenty-nine",
    "thirty",
    "thirty-one",
    "thirty-two",
    "thirty-three",
    "thirty-four",
    "thirty-five",
    "thirty-six",
    "thirty-seven",
    "thirty-eight",
    "thirty-nine",
    "forty",
    "forty-one",
    "forty-two",
    "forty-three",
    "forty-four",
    "forty-five",
    "forty-six",
    "forty-seven",
    "forty-eight",
    "forty-nine",
    "fifty",
]

LETTERS_NOT_IN_NUMBER_WORDS: str = "abcdjkmpqz"

LETTER_RANGES_INCLUSIVE = dict(
    e=(25, 32),
    f=(4, 9),
    h=(3, 8),
    i=(8, 14),
    n=(17, 23),
    o=(12, 17),
    r=(3, 8),
    s=(24, 30),
    t=(18, 24),
    u=(1, 6),
    v=(3, 8),
    w=(7, 13),
)

class Profile:
    letters = "efghilnorstuvwxy"

    @classmethod
    def from_(cls, array: List26) -> Self:
        profile = cls()
        profile.arr = [array[ord(l) - ord("a")] for l in cls.letters]
        return profile

    def __init__(self):
        self.arr: List16 = [0] * len(self.letters)

    def __setitem__(self, name: str, value: int, /) -> None:
        idx = self.letters.index(name)
        self.arr[idx] = value

    def __getitem__(self, name: str) -> int:
        idx = self.letters.index(name)
        return self.arr[idx]

    def add(self, other: "Profile") -> "Profile":
        p = Profile()
        p.arr = [a + b for a, b in zip(self.arr, other.arr)]
        return p

    def add_list26(self, arr: List26) -> List26:
        sum = arr[:]
        for letter in self.letters:
            sum[ord(letter) - ord("a")] += self[letter]
        return sum

    def with_(self, initial_constants: List26) -> List26:
        return [
            initial_constants[0],
            initial_constants[1],
            initial_constants[2],
            initial_constants[3],
            self["e"],
            self["f"],
            self["g"],
            self["h"],
            self["i"],
            initial_constants[9],
            initial_constants[10],
            self["l"],
            initial_constants[12],
            self["n"],
            self["o"],
            initial_constants[15],
            initial_constants[16],
            self["r"],
            self["s"],
            self["t"],
            self["u"],
            self["v"],
            self["w"],
            self["x"],
            self["y"],
            initial_constants[25],
        ]

    def __repr__(self):
        info = ", ".join(f"{l}={n}" for l, n in zip(self.letters, self.arr))
        return f"Profile({info})"


def number_profiles() -> list[Profile]:
    result = []
    for i, number_word in enumerate(NUMBER_WORDS):
        profile = Profile()
        letters = [c for c in number_word.lower() if c.isalpha()]
        for letter in letters:
            profile[letter] += 1
        if i != 1:
            profile["s"] += 1
        result.append(profile)
    return result


def initial_text_constants(input: str, profiles: list[Profile]) -> List26:
    constants: List26 = [1] * 26
    for letter in input.lower():
        if letter.isalpha():
            constants[ord(letter) - ord("a")] += 1
    for letter in LETTERS_NOT_IN_NUMBER_WORDS:
        count = constants[ord(letter) - ord("a")]
        constants = profiles[count].add_list26(constants)
    return constants


def pangram_machine(
    initial_constants: List26,
    profiles: list[Profile],
    on_solution: Callable[[List26], None],
):
    sumprofile_initial = Profile.from_(initial_constants)
    num_iterations = 0

    letters = "".join(LETTER_RANGES_INCLUSIVE.keys())
    ranges = [range(LETTER_RANGES_INCLUSIVE[l][0], LETTER_RANGES_INCLUSIVE[l][1] + 1) for l in letters]
    for counters in itertools.product(*ranges, repeat=1):
        num_iterations += 1
        sumprofile = sumprofile_initial
        for c in counters:
            sumprofile = sumprofile.add(profiles[c])

        # Detect the values for g, l, x, y based on the window-detectors optimisation.
        detected_g = sumprofile["g"]
        if not (2 <= detected_g <= 7) or detected_g == 6:
            continue

        detected_l = sumprofile["l"]
        if detected_l > 4:
            continue

        detected_x = sumprofile["x"]
        if detected_x > 5:
            continue

        detected_y = sumprofile["y"]
        if not (3 <= detected_y <= 5):
            continue

        # Calculate the final sumprofile.
        sumprofile = sumprofile.add(profiles[int(detected_g)])
        sumprofile = sumprofile.add(profiles[int(detected_l)])
        sumprofile = sumprofile.add(profiles[int(detected_x)])
        sumprofile = sumprofile.add(profiles[int(detected_y)])

        # Check if the claimed numbers balance with the true numbers.
        match = all(c == sumprofile[l] for l, c in zip(letters, counters))
        if not match:
            continue

        on_solution(sumprofile.with_(initial_constants))

    return num_iterations


def on_solution(out: List26):
    print("EUREKA!", out)
    sys.stdout.flush()


def main():
    profiles = number_profiles()
    initial_constants = initial_text_constants("This autogram contains and", profiles)
    time_started = time.perf_counter()
    num_iterations = pangram_machine(initial_constants, profiles, on_solution)
    time_taken = time.perf_counter() - time_started
    megahertz = num_iterations / time_taken / 1_000_000
    print(f"Finished {num_iterations} iterations in {time_taken} seconds which is equivalent to {megahertz} MHz.")


if __name__ == "__main__":
    main()
