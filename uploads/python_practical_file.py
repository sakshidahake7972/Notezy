"""
Notezy Practical File — Python Programming Lab (Semester 2)
Contains clean sample programs with output demonstrations.
"""

from collections import Counter


def is_prime(n: int) -> bool:
    """Practical 1: Check whether a number is prime."""
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def fibonacci(count: int) -> list[int]:
    """Practical 2: Generate Fibonacci series."""
    seq = [0, 1]
    while len(seq) < count:
        seq.append(seq[-1] + seq[-2])
    return seq[:count]


class Student:
    """Practical 3: Basic OOP Student Record class."""

    def __init__(self, name: str, roll_no: str, marks: list[float]):
        self.name = name
        self.roll_no = roll_no
        self.marks = marks

    def average(self) -> float:
        return sum(self.marks) / len(self.marks) if self.marks else 0.0

    def grade(self) -> str:
        avg = self.average()
        if avg >= 85:
            return "A"
        if avg >= 70:
            return "B"
        if avg >= 55:
            return "C"
        return "D"


def word_frequency(text: str) -> dict[str, int]:
    """Practical 4: Count word frequency in a paragraph."""
    words = [w.strip(".,!?;:").lower() for w in text.split()]
    return dict(Counter(words))


if __name__ == "__main__":
    print("Is 29 prime?", is_prime(29))
    print("Fibonacci(8):", fibonacci(8))
    s = Student("Ananya", "CS204", [88, 92, 79, 85])
    print(f"{s.name} ({s.roll_no}) -> Avg: {s.average():.2f}, Grade: {s.grade()}")
    print("Word count:", word_frequency("Notezy helps students share study notes and notes easily!"))
