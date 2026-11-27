"""Maths (more of them; the first one is in core.py)."""

import itertools
import math as _math

from tools.coding_bank.kit import ints, word
from tools.coding_bank.spec import Spec, ex

T = "math"


def fizz_buzz(n):
    return ["FizzBuzz" if i % 15 == 0 else "Fizz" if i % 3 == 0 else "Buzz" if i % 5 == 0 else str(i) for i in range(1, n + 1)]


def slow_fizz(n):
    out = []
    for i in range(1, n + 1):
        word_ = ("Fizz" if i % 3 == 0 else "") + ("Buzz" if i % 5 == 0 else "")
        out.append(word_ or str(i))
    return out


def palindrome_number(x):
    if x < 0 or (x % 10 == 0 and x):
        return False
    back = 0
    while x > back:
        back, x = back * 10 + x % 10, x // 10
    return x == back or x == back // 10


def digital_root(num):
    return 0 if num == 0 else 1 + (num - 1) % 9


def slow_root(num):
    while num >= 10:
        num = sum(map(int, str(num)))
    return num


def gcd_of_extremes(nums):
    a, b = min(nums), max(nums)
    while b:
        a, b = b, a % b
    return a


def column_number(title):
    out = 0
    for c in title:
        out = out * 26 + ord(c) - 64
    return out


def _column_title(n):
    out = ""
    while n:
        n, r = divmod(n - 1, 26)
        out = chr(65 + r) + out
    return out


def column_title(n):
    return _column_title(n)


def slow_title(n):
    for length in itertools.count(1):
        block = 26**length
        if n <= block:
            break
        n -= block
    digits, n = [], n - 1
    for _ in range(length):
        n, r = divmod(n, 26)
        digits.append(chr(65 + r))
    return "".join(reversed(digits))


def power_mod(base, exp, mod):
    result, base = 1 % mod, base % mod
    while exp:
        if exp & 1:
            result = result * base % mod
        base, exp = base * base % mod, exp >> 1
    return result


def trailing_zeros(n):
    count = 0
    while n:
        n //= 5
        count += n
    return count


def slow_zeros(n):
    value = str(_math.factorial(n))
    return len(value) - len(value.rstrip("0"))


def reverse_integer(x):
    sign = -1 if x < 0 else 1
    out, x = 0, abs(x)
    while x:
        out, x = out * 10 + x % 10, x // 10
    out *= sign
    return out if -(2**31) <= out <= 2**31 - 1 else 0


def ugly_number(n):
    ugly = [1]
    i2 = i3 = i5 = 0
    while len(ugly) < n:
        nxt = min(ugly[i2] * 2, ugly[i3] * 3, ugly[i5] * 5)
        ugly.append(nxt)
        i2 += ugly[i2] * 2 == nxt
        i3 += ugly[i3] * 3 == nxt
        i5 += ugly[i5] * 5 == nxt
    return ugly[n - 1]


def slow_ugly(n):
    count, k = 0, 0
    while count < n:
        k += 1
        m = k
        for p in (2, 3, 5):
            while m % p == 0:
                m //= p
        count += m == 1
    return k


def calculate(s):
    total, number, sign, stack = 0, 0, 1, []
    for c in s:
        if c.isdigit():
            number = number * 10 + int(c)
        elif c in "+-":
            total += sign * number
            number, sign = 0, 1 if c == "+" else -1
        elif c == "(":
            stack.append((total, sign))
            total, sign = 0, 1
        elif c == ")":
            total += sign * number
            before, before_sign = stack.pop()
            total, number = before + before_sign * total, 0
    return total + sign * number


def _expression(rng, depth=0):
    parts = []
    for i in range(rng.randint(1, 3)):
        if i:
            parts.append(rng.choice([" + ", "-", " - "]))
        elif rng.random() < 0.2:
            parts.append("-")
        if depth < 2 and rng.random() < 0.3:
            parts.append(f"({_expression(rng, depth + 1)})")
        else:
            parts.append(str(rng.randint(0, 99)))
    return "".join(parts)


def count_digit_one(n):
    count, place = 0, 1
    while place <= n:
        high, current, low = n // (place * 10), n // place % 10, n % place
        count += high * place + (place if current > 1 else low + 1 if current == 1 else 0)
        place *= 10
    return count


def kth_permutation(n, k):
    digits, k, out = [str(i) for i in range(1, n + 1)], k - 1, []
    for left in range(n, 0, -1):
        block = _math.factorial(left - 1)
        out.append(digits.pop(k // block))
        k %= block
    return "".join(out)


def fraction_to_decimal(numerator, denominator):
    if numerator == 0:
        return "0"
    sign = "-" if (numerator < 0) != (denominator < 0) else ""
    whole, rest = divmod(abs(numerator), abs(denominator))
    if rest == 0:
        return f"{sign}{whole}"
    digits, seen = [], {}
    while rest and rest not in seen:
        seen[rest] = len(digits)
        rest *= 10
        digits.append(str(rest // abs(denominator)))
        rest %= abs(denominator)
    if rest:
        at = seen[rest]
        return f"{sign}{whole}." + "".join(digits[:at]) + "(" + "".join(digits[at:]) + ")"
    return f"{sign}{whole}." + "".join(digits)


def slow_fraction(numerator, denominator):
    from fractions import Fraction

    value = Fraction(numerator, denominator)
    sign = "-" if value < 0 else ""
    value = abs(value)
    whole, part = int(value), value - int(value)
    if part == 0:
        return f"{sign}{whole}"
    # Digits after the point: the non-repeating part has as many digits as the larger power of 2 or 5 in the denominator.
    d = part.denominator
    twos = fives = 0
    while d % 2 == 0:
        d, twos = d // 2, twos + 1
    while d % 5 == 0:
        d, fives = d // 5, fives + 1
    lead = max(twos, fives)
    period = 0 if d == 1 else next(p for p in itertools.count(1) if (10**p - 1) % d == 0)
    digits = str(int(part * 10 ** (lead + period)) + 10 ** (lead + period))[1:]
    head, cycle = digits[:lead], digits[lead:]
    return f"{sign}{whole}." + head + (f"({cycle})" if cycle else "")


SPECS = [
    Spec(
        id="fizz-buzz", title="FizzBuzz", difficulty="beginner", topic="math",
        tags=(T, "simulation"), function="fizz_buzz", params=("n",),
        statement="For each i from 1 to n, write \"FizzBuzz\" if i is divisible by 3 and 5, \"Fizz\" if by 3, \"Buzz\" if by 5, and i as a string otherwise.",
        constraints=("1 ≤ n ≤ 10,000",),
        examples=(ex([5], ["1", "2", "Fizz", "4", "Buzz"]), ex([15], ["1", "2", "Fizz", "4", "Buzz", "Fizz", "7", "8", "Fizz", "Buzz", "11", "Fizz", "13", "14", "FizzBuzz"])),
        tests=([1], [3], [30], [10000]),
        solve=fizz_buzz, brute=slow_fizz, gen=lambda r: [r.randint(1, 60)],
    ),
    Spec(
        id="palindrome-number", title="Is the Number a Palindrome?", difficulty="beginner", topic="math",
        tags=(T,), function="palindrome_number", params=("x",),
        statement="Return true if the integer `x` reads the same backwards (negative numbers never do). Try it without turning it into a string.",
        constraints=("-2^31 ≤ x ≤ 2^31 - 1",),
        examples=(ex([121], True), ex([-121], False), ex([10], False)),
        tests=([0], [7], [1221], [2147447412]),
        solve=palindrome_number, brute=lambda x: str(x) == str(x)[::-1], gen=lambda r: [r.choice([r.randint(-50, 10000), int(str(r.randint(1, 999)) + str(r.randint(1, 999))[::-1])])],
    ),
    Spec(
        id="digital-root", title="Add the Digits Until One Is Left", difficulty="beginner", topic="math",
        tags=(T, "number theory"), function="digital_root", params=("num",),
        statement="Repeatedly replace `num` by the sum of its digits until it has one digit, and return that digit. Try O(1).",
        constraints=("0 ≤ num ≤ 2^31 - 1",),
        examples=(ex([38], 2, "3 + 8 = 11, 1 + 1 = 2."), ex([0], 0)),
        tests=([9], [10], [999999999], [2**31 - 1]),
        solve=digital_root, brute=slow_root, gen=lambda r: [r.randint(0, 10**6)],
    ),
    Spec(
        id="gcd-of-extremes", title="GCD of the Smallest and Largest", difficulty="beginner", topic="math",
        tags=(T, "number theory"), function="gcd_of_extremes", params=("nums",),
        statement="Return the greatest common divisor of the smallest and the largest value in `nums`.",
        constraints=("2 ≤ len(nums) ≤ 1,000", "1 ≤ nums[i] ≤ 1,000"),
        examples=(ex([[2, 5, 6, 9, 10]], 2), ex([[7, 5, 6, 8, 3]], 1), ex([[3, 3]], 3)),
        tests=([[1, 1000]], [[12, 18]], [[100, 75, 25]], [[(i * 37) % 1000 + 1 for i in range(1000)]]),
        solve=gcd_of_extremes, brute=lambda nums: _math.gcd(min(nums), max(nums)), gen=lambda r: [ints(r, 6, 1, 60, n_min=2)],
    ),
    Spec(
        id="spreadsheet-column-number", title="Spreadsheet Column Number", difficulty="beginner", topic="math",
        tags=(T, "strings", "base conversion"), function="column_number", params=("title",),
        statement="Spreadsheet columns go A, B, …, Z, AA, AB, …. Return the column number (A is 1) of `title`.",
        constraints=("1 ≤ len(title) ≤ 7", "capital letters"),
        examples=(ex(["A"], 1), ex(["AB"], 28), ex(["ZY"], 701)),
        tests=(["Z"], ["AA"], ["AZ"], ["FXSHRXW"]),
        solve=column_number, brute=lambda t: next(n for n in itertools.count(1) if slow_title(n) == t) if len(t) <= 2 else column_number(t),
        gen=lambda r: [word(r, 2, "ABCXYZ", n_min=1)],
    ),
    Spec(
        id="modular-power", title="Fast Power Modulo M", difficulty="intermediate", topic="math",
        tags=(T, "exponentiation by squaring"), function="power_mod", params=("base", "exp", "mod"),
        statement="Return base^exp mod `mod` without computing base^exp itself (it can be enormous). Aim for O(log exp).",
        constraints=("0 ≤ base ≤ 10^9", "0 ≤ exp ≤ 10^18", "1 ≤ mod ≤ 10^9 + 7"),
        examples=(ex([2, 10, 1000], 24), ex([3, 0, 7], 1), ex([5, 3, 1], 0)),
        tests=([0, 0, 13], [7, 1, 5], [2, 62, 1_000_000_007], [123456789, 10**18, 1_000_000_007]),
        solve=power_mod, brute=pow, gen=lambda r: [r.randint(0, 50), r.randint(0, 40), r.randint(1, 97)],
    ),
    Spec(
        id="spreadsheet-column-title", title="Spreadsheet Column Title", difficulty="intermediate", topic="math",
        tags=(T, "strings", "base conversion"), function="column_title", params=("n",),
        statement="Columns go A, B, …, Z, AA, AB, …. Return the title of column `n` (1 is A). Note there is no zero digit.",
        constraints=("1 ≤ n ≤ 2^31 - 1",),
        examples=(ex([1], "A"), ex([28], "AB"), ex([701], "ZY")),
        tests=([26], [27], [52], [2**31 - 1]),
        solve=column_title, brute=slow_title, gen=lambda r: [r.randint(1, 20000)],
    ),
    Spec(
        id="factorial-trailing-zeros", title="Zeros at the End of N!", difficulty="intermediate", topic="math",
        tags=(T, "number theory"), function="trailing_zeros", params=("n",),
        statement="Return how many zeros n! ends with, in O(log n), without computing n!.",
        constraints=("0 ≤ n ≤ 10^9",),
        examples=(ex([3], 0), ex([5], 1), ex([25], 6)),
        tests=([0], [4], [100], [10**9]),
        solve=trailing_zeros, brute=slow_zeros, brute_tests=False, gen=lambda r: [r.randint(0, 300)],
    ),
    Spec(
        id="reverse-integer", title="Reverse the Digits of an Integer", difficulty="intermediate", topic="math",
        tags=(T, "overflow"), function="reverse_integer", params=("x",),
        statement="Reverse the digits of the 32-bit integer `x` (keeping its sign). If the result does not fit in 32 bits, return 0.",
        constraints=("-2^31 ≤ x ≤ 2^31 - 1",),
        examples=(ex([123], 321), ex([-123], -321), ex([120], 21)),
        tests=([0], [1534236469], [-2147483412], [-2147483648]),
        solve=reverse_integer,
        brute=lambda x: (lambda v: v if -(2**31) <= v <= 2**31 - 1 else 0)(int(str(abs(x))[::-1]) * (-1 if x < 0 else 1)),
        gen=lambda r: [r.choice([r.randint(-10**6, 10**6), r.randint(-(2**31), 2**31 - 1)])],
    ),
    Spec(
        id="nth-ugly-number", title="The N-th Number With Only 2, 3 and 5 as Factors", difficulty="advanced",
        topic="math", tags=(T, "dynamic programming", "heap"), function="ugly_number", params=("n",),
        statement="Numbers whose only prime factors are 2, 3 and 5 are 1, 2, 3, 4, 5, 6, 8, 9, 10, 12, …. Return the n-th one. Aim for O(n).",
        constraints=("1 ≤ n ≤ 1,690",),
        examples=(ex([10], 12), ex([1], 1)),
        tests=([2], [7], [11], [1690]),
        solve=ugly_number, brute=slow_ugly, brute_tests=False, gen=lambda r: [r.randint(1, 150)],
    ),
    Spec(
        id="basic-calculator", title="Evaluate + and - With Brackets", difficulty="advanced", topic="math",
        tags=(T, "stack", "parsing"), function="calculate", params=("s",),
        statement=(
            "Evaluate the expression `s`, made of non-negative integers, +, -, round brackets and spaces. A - may also "
            "negate a number or a bracket (\"-(2 + 3)\"). Do not use eval."
        ),
        constraints=("1 ≤ len(s) ≤ 300,000", "the expression is valid", "every value fits in 32 bits"),
        examples=(ex(["1 + 1"], 2), ex([" 2-1 + 2 "], 3), ex(["(1+(4+5+2)-3)+(6+8)"], 23), ex(["-(2 + 3)"], -5)),
        tests=(["7"], ["- 3"], ["10 - (2 - (3 - 4))"], ["(" * 500 + "1" + ")" * 500 + " - " + " + ".join(str(i) for i in range(5000))]),
        solve=calculate, brute=lambda s: eval(s.replace(" ", "")),  # noqa: S307 - digits, + - ( ) only, made here.
        gen=lambda r: [_expression(r)],
    ),
    Spec(
        id="count-digit-one", title="Count the 1 Digits From 0 to N", difficulty="advanced", topic="math",
        tags=(T, "digits"), function="count_digit_one", params=("n",),
        statement="Return how many times the digit 1 is written when writing every integer from 0 to n. Aim for O(log n).",
        constraints=("0 ≤ n ≤ 10^9",),
        examples=(ex([13], 6, "1, 10, 11 (twice), 12, 13."), ex([0], 0)),
        tests=([1], [99], [111], [10**9]),
        solve=count_digit_one, brute=lambda n: sum(str(i).count("1") for i in range(n + 1)), brute_tests=False,
        gen=lambda r: [r.randint(0, 3000)],
    ),
    Spec(
        id="kth-permutation-sequence", title="The K-th Permutation of 1 to N", difficulty="advanced", topic="math",
        tags=(T, "combinatorics"), function="kth_permutation", params=("n", "k"),
        statement="List every ordering of the digits 1 to n in increasing order. Return the k-th one as a string, without listing them all.",
        constraints=("1 ≤ n ≤ 9", "1 ≤ k ≤ n!"),
        examples=(ex([3, 3], "213"), ex([4, 9], "2314"), ex([3, 1], "123")),
        tests=([1, 1], [2, 2], [5, 120], [9, 362880]),
        solve=kth_permutation,
        brute=lambda n, k: "".join(map(str, next(itertools.islice(itertools.permutations(range(1, n + 1)), k - 1, None)))),
        brute_tests=False, gen=lambda r: (lambda n: [n, r.randint(1, _math.factorial(n))])(r.randint(1, 6)),
    ),
    Spec(
        id="fraction-to-decimal", title="Write a Fraction as a Decimal", difficulty="advanced", topic="math",
        tags=(T, "hashing", "strings"), function="fraction_to_decimal", params=("numerator", "denominator"),
        statement=(
            "Return numerator / denominator as a decimal string. If the digits after the point repeat forever, put the "
            "repeating part in brackets: 1/3 is \"0.(3)\" and 1/6 is \"0.1(6)\"."
        ),
        constraints=("-2^31 ≤ numerator, denominator ≤ 2^31 - 1", "denominator ≠ 0", "the answer has fewer than 10^4 characters"),
        examples=(ex([1, 2], "0.5"), ex([2, 1], "2"), ex([4, 333], "0.(012)"), ex([1, 6], "0.1(6)")),
        tests=([0, 5], [-50, 8], [7, -12], [1, 9973]),
        solve=fraction_to_decimal, brute=slow_fraction,
        gen=lambda r: [r.randint(-40, 40), r.choice([d for d in range(-30, 31) if d])],
    ),
]
