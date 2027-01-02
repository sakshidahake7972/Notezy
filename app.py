"""
Notezy - College Student Study Hub (Python Flask + SQLite)
==========================================================
Features:
- Responsive white & purple web interface
- Student Notes, Previous Year Question Papers (PYQs), and Practical Files
- Live search and filtering (subject, semester, category)
- Real student registration & login (Werkzeug password hashing + Flask sessions)
- File upload & safe notes download with download counter
- Student dashboard with bookmarks, uploads, and download history
- Contact form saved to SQLite database
"""

from __future__ import annotations

import os
import secrets
import sqlite3
import uuid
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    Response,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "notezy.db"
UPLOAD_FOLDER = BASE_DIR / "uploads"

ALLOWED_EXTENSIONS = {
    "pdf", "txt", "md", "doc", "docx", "ppt", "pptx",
    "py", "c", "cpp", "java", "js", "html", "css", "sql", "zip",
}

SUBJECTS = [
    "Data Structures",
    "DBMS",
    "Operating Systems",
    "Computer Networks",
    "Python Programming",
    "Web Development",
    "Discrete Mathematics",
    "Software Engineering",
    "Object-Oriented Programming",
]

SEMESTERS = ["Sem 1", "Sem 2", "Sem 3", "Sem 4", "Sem 5", "Sem 6", "Sem 7", "Sem 8"]

app = Flask(__name__)
# ==========================================
# GOOGLE SEO CONFIGURATION
# ==========================================

BASE_URL = "https://notezy-1lic.onrender.com"


# Robots.txt
@app.route("/robots.txt")
def robots_txt():
    content = f"""User-agent: *
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    return Response(content, mimetype="text/plain")


# Sitemap.xml
@app.route("/sitemap.xml")
def sitemap():
    pages = [
        "",
        "/about",
        "/contact",
        "/login",
        "/register"
    ]

    xml_urls = ""

    for page in pages:
        xml_urls += f"""
        <url>
            <loc>{BASE_URL}{page}</loc>
        </url>
        """

    xml_content = f"""<?xml version="1.0" encoding="UTF-8"?>
    <urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
        {xml_urls}
    </urlset>
    """

    return Response(
        xml_content,
        mimetype="application/xml"
    )


# Google Search Console Verification
# Replace the filename below with your ACTUAL
# verification filename provided by Google.
@app.route("/google81484c2ca8defc9d.html")
def google_verification():
    return Response(
        "google-site-verification: google81484c2ca8defc9d.html",
        mimetype="text/html"
    )
# Set NOTEZY_SECRET_KEY in production environment.
app.config["SECRET_KEY"] = os.environ.get("NOTEZY_SECRET_KEY", "notezy-local-dev-secret-change-in-production")
app.config["UPLOAD_FOLDER"] = str(UPLOAD_FOLDER)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024  # 16 MB max upload
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------------------
# Sample Downloadable Files (seeded locally on first run)
# ---------------------------------------------------------------------------
SAMPLE_RESOURCES = [
    {
        "title": "Data Structures & Algorithms — Complete Unit Notes",
        "category": "notes",
        "subject": "Data Structures",
        "semester": "Sem 3",
        "year": "2026",
        "description": "Concise revision notes covering Arrays, Linked Lists, Stacks, Queues, Trees, BST, Graphs, BFS/DFS, and Time Complexity Cheat Sheet.",
        "author": "Aarav Sharma",
        "file_type": "MD",
        "filename": "dsa_unit_notes.md",
        "content": """# Data Structures & Algorithms — Complete Unit Notes
Course: B.Tech / BCA | Semester 3 | Prepared for Notezy

## 1. Time & Space Complexity Quick Reference
- Array Access: O(1) | Search: O(n) | Binary Search (sorted): O(log n)
- Linked List Insert at Head: O(1) | Search: O(n)
- Stack / Queue Push, Pop, Peek: O(1)
- Merge Sort: O(n log n) time, O(n) space
- Quick Sort: O(n log n) avg, O(n^2) worst case
- Hash Table Lookup: O(1) average

## 2. Linear Data Structures
- Arrays: Contiguous memory allocation; ideal for random access.
- Linked Lists: Nodes connected by pointers; dynamic sizing and fast insertion/deletion.
- Stacks (LIFO): Used for recursion, expression evaluation, undo history, and DFS.
- Queues (FIFO): Used for CPU scheduling, print buffers, and BFS traversal.

## 3. Non-Linear Data Structures
- Binary Tree Traversals:
  - Inorder: Left -> Root -> Right (sorted output for BST)
  - Preorder: Root -> Left -> Right
  - Postorder: Left -> Right -> Root
- Graphs: Adjacency Matrix (O(V^2) space) vs Adjacency List (O(V + E) space).
- Dijkstra's Algorithm finds shortest paths from a source when edge weights are non-negative.

## 4. Exam Tip
Always state both average and worst-case complexities when comparing sorting algorithms.
""",
    },
    {
        "title": "DBMS Normalization, SQL & Transactions Handbook",
        "category": "notes",
        "subject": "DBMS",
        "semester": "Sem 4",
        "year": "2026",
        "description": "Clear walkthrough of ER Diagrams, 1NF to BCNF normalization, SQL JOINs, indexing, ACID properties, and concurrency control.",
        "author": "Ananya Verma",
        "file_type": "MD",
        "filename": "dbms_handbook.md",
        "content": """# DBMS Normalization, SQL & Transactions Handbook
Course: B.Tech / BCA | Semester 4 | Notezy Study Notes

## 1. Normal Forms
- 1NF: All attributes must hold atomic (indivisible) values; no repeating groups.
- 2NF: Must be in 1NF and have no partial dependency on a composite primary key.
- 3NF: Must be in 2NF and have no transitive dependency (non-key -> non-key).
- BCNF: For every functional dependency X -> Y, X must be a superkey.

## 2. SQL JOIN Summary
- INNER JOIN: Matching rows from both tables.
- LEFT JOIN: All rows from left table + matching rows from right.
- RIGHT JOIN: All rows from right table + matching rows from left.
- GROUP BY + HAVING: Aggregate rows and filter grouped results.

## 3. ACID Properties
- Atomicity: All operations succeed or none are applied.
- Consistency: Database moves from one valid state to another.
- Isolation: Concurrent transactions do not interfere improperly.
- Durability: Committed changes persist even after a system crash.

## 4. Indexing
B+ Trees keep data sorted and allow logarithmic search, range queries, and efficient disk reads.
""",
    },
    {
        "title": "Operating Systems — CPU Scheduling & Deadlocks",
        "category": "notes",
        "subject": "Operating Systems",
        "semester": "Sem 4",
        "year": "2026",
        "description": "High-yield notes on process lifecycle, FCFS, SJF, Round Robin scheduling, semaphores, paging, virtual memory, and Banker's algorithm.",
        "author": "Rohan Kulkarni",
        "file_type": "MD",
        "filename": "os_scheduling_deadlocks.md",
        "content": """# Operating Systems — CPU Scheduling & Deadlocks
Semester 4 | Notezy Study Notes

## 1. Process States
New -> Ready -> Running -> Waiting/Blocked -> Terminated.

## 2. CPU Scheduling Algorithms
- FCFS: Simple, non-preemptive, prone to convoy effect.
- SJF: Optimal average waiting time, may cause starvation.
- Round Robin: Preemptive with fixed time quantum; fair for time-sharing systems.
- Priority Scheduling: Aging solves starvation of low-priority processes.

## 3. Coffman Conditions for Deadlock
1. Mutual Exclusion
2. Hold and Wait
3. No Preemption
4. Circular Wait

Break any one condition to prevent deadlock. Banker's Algorithm checks for a safe sequence before granting resources.

## 4. Memory Management
- Paging avoids external fragmentation; page size equals frame size.
- Thrashing occurs when a process spends more time swapping pages than executing.
""",
    },
    {
        "title": "Computer Networks — OSI vs TCP/IP & Subnetting",
        "category": "notes",
        "subject": "Computer Networks",
        "semester": "Sem 5",
        "year": "2025",
        "description": "Layer-by-layer breakdown of OSI & TCP/IP models, TCP three-way handshake, DNS, HTTP/HTTPS, CIDR subnetting examples, and routing.",
        "author": "Priya Nair",
        "file_type": "MD",
        "filename": "cn_osi_subnetting.md",
        "content": """# Computer Networks — OSI vs TCP/IP & Subnetting
Semester 5 | Notezy Study Notes

## 1. OSI 7 Layers
7. Application (HTTP, DNS, SMTP, FTP)
6. Presentation (Encryption, Compression)
5. Session (Dialog Control)
4. Transport (TCP, UDP)
3. Network (IP, ICMP, Routing)
2. Data Link (MAC, Ethernet, Switching)
1. Physical (Bits, Cables, Signals)

## 2. TCP vs UDP
- TCP: Connection-oriented, reliable, ordered, flow & congestion control.
- UDP: Connectionless, lightweight, fast (used in streaming, DNS, gaming).

## 3. TCP Three-Way Handshake
Client -> SYN -> Server
Server -> SYN-ACK -> Client
Client -> ACK -> Server

## 4. Subnetting Quick Formula
- Number of subnets = 2^s (borrowed bits)
- Usable hosts per subnet = 2^h - 2 (remaining host bits minus network & broadcast)
""",
    },
    {
        "title": "DBMS End-Semester Question Paper (2025)",
        "category": "pyq",
        "subject": "DBMS",
        "semester": "Sem 4",
        "year": "2025",
        "description": "Full university-style end-semester paper with Part A short conceptual questions and Part B SQL, ER diagram, and normalization problems.",
        "author": "Exam Archive",
        "file_type": "TXT",
        "filename": "dbms_pyq_2025.txt",
        "content": """NOTEZY PYQ ARCHIVE — DBMS END-SEMESTER EXAMINATION (2025)
Duration: 3 Hours | Maximum Marks: 70
==========================================================

SECTION A — Short Answer Questions (5 x 4 = 20 Marks)
1. Differentiate between Logical and Physical Data Independence.
2. Explain Candidate Key, Primary Key, and Foreign Key with examples.
3. Define ACID properties of a database transaction.
4. What is a View in SQL? Why is it used?
5. State the difference between DELETE, TRUNCATE, and DROP.

SECTION B — Long Answer Questions (5 x 10 = 50 Marks)
6. Draw an ER diagram for a College Library Management System showing entities,
   relationships, cardinalities, and keys. Convert it into relational tables.
7. Normalize the relation R(StudentID, CourseID, StudentName, CourseName,
   Instructor, InstructorPhone) up to BCNF. Show each step clearly.
8. Given tables Employee(emp_id, name, dept_id, salary) and Department(dept_id,
   dept_name), write SQL queries to:
   (a) Find departments with average salary > 55000.
   (b) List the second highest salary.
   (c) Display employees along with their department name using JOIN.
9. Explain Conflict Serializability using precedence graphs with an example.
10. Compare B-Tree and B+ Tree indexing in terms of structure and query speed.
""",
    },
    {
        "title": "Data Structures Mid & End-Sem PYQ (2024)",
        "category": "pyq",
        "subject": "Data Structures",
        "semester": "Sem 3",
        "year": "2024",
        "description": "Previous year paper focusing on infix-to-postfix conversion, AVL rotations, heap sort, Dijkstra's shortest path, and hashing.",
        "author": "Exam Archive",
        "file_type": "TXT",
        "filename": "dsa_pyq_2024.txt",
        "content": """NOTEZY PYQ ARCHIVE — DATA STRUCTURES EXAMINATION (2024)
Duration: 3 Hours | Maximum Marks: 70
==========================================================

SECTION A (5 x 4 = 20 Marks)
1. Define asymptotic notations: Big-O, Omega, and Theta.
2. Write the algorithm to detect a loop in a singly linked list.
3. Convert the infix expression A + B * (C - D) / E into postfix.
4. Distinguish between BFS and DFS with suitable applications.
5. What are collision resolution techniques in hashing?

SECTION B (5 x 10 = 50 Marks)
6. Implement Queue operations using two Stacks and analyze complexity.
7. Construct an AVL tree by inserting: 30, 20, 40, 10, 25, 5, 35. Label rotations.
8. Trace Quick Sort on the array [42, 17, 65, 23, 8, 54, 31].
9. Apply Dijkstra's algorithm on a weighted graph of 5 vertices from source A.
10. Compare Binary Search Tree, AVL Tree, and Heap data structures.
""",
    },
    {
        "title": "Operating Systems University Paper (2023)",
        "category": "pyq",
        "subject": "Operating Systems",
        "semester": "Sem 4",
        "year": "2023",
        "description": "Important solved-style exam prompts on Gantt charts, page replacement (LRU, FIFO, Optimal), producer-consumer, and disk scheduling.",
        "author": "Exam Archive",
        "file_type": "TXT",
        "filename": "os_pyq_2023.txt",
        "content": """NOTEZY PYQ ARCHIVE — OPERATING SYSTEMS EXAMINATION (2023)
Duration: 3 Hours | Maximum Marks: 70
==========================================================

1. Explain the difference between a Process and a Thread.
2. Calculate average waiting time and turnaround time using FCFS, SJF, and
   Round Robin (quantum = 3) for given arrival and burst times.
3. Write pseudocode for the Producer-Consumer problem using semaphores.
4. Explain Banker's Algorithm for deadlock avoidance with a safe-state example.
5. Compare FIFO, LRU, and Optimal page replacement on reference string:
   7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2 (3 frames).
6. Differentiate between Paging and Segmentation.
7. Discuss SSTF, SCAN, and C-SCAN disk scheduling algorithms.
""",
    },
    {
        "title": "Python Programming Lab — Practical File (10 Programs)",
        "category": "practical",
        "subject": "Python Programming",
        "semester": "Sem 2",
        "year": "2026",
        "description": "Ready-to-run Python practical file covering prime checks, Fibonacci, file I/O, OOP student class, exception handling, and dictionary stats.",
        "author": "Kabir Mehta",
        "file_type": "PY",
        "filename": "python_practical_file.py",
        "content": '''"""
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
''',
    },
    {
        "title": "SQL Practical Lab Manual — Queries & Joins",
        "category": "practical",
        "subject": "DBMS",
        "semester": "Sem 4",
        "year": "2026",
        "description": "Complete SQL lab scripts with CREATE TABLE, constraints, INSERT data, INNER/LEFT JOINs, GROUP BY, subqueries, and views.",
        "author": "Sneha Patel",
        "file_type": "SQL",
        "filename": "sql_lab_manual.sql",
        "content": """-- Notezy Practical File: DBMS SQL Lab Manual (Semester 4)

CREATE TABLE departments (
    dept_id INT PRIMARY KEY,
    dept_name VARCHAR(60) NOT NULL UNIQUE
);

CREATE TABLE students (
    student_id INT PRIMARY KEY,
    full_name VARCHAR(80) NOT NULL,
    dept_id INT,
    semester INT CHECK (semester BETWEEN 1 AND 8),
    cgpa DECIMAL(3, 2),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);

INSERT INTO departments (dept_id, dept_name) VALUES
(1, 'Computer Science'),
(2, 'Information Technology'),
(3, 'Electronics');

INSERT INTO students (student_id, full_name, dept_id, semester, cgpa) VALUES
(101, 'Aarav Sharma', 1, 4, 8.95),
(102, 'Ananya Verma', 1, 4, 9.20),
(103, 'Rohan Kulkarni', 2, 4, 8.40),
(104, 'Priya Nair', 3, 4, 8.75);

-- 1. Join students with department names
SELECT s.student_id, s.full_name, d.dept_name, s.cgpa
FROM students s
INNER JOIN departments d ON s.dept_id = d.dept_id
ORDER BY s.cgpa DESC;

-- 2. Average CGPA per department
SELECT d.dept_name, ROUND(AVG(s.cgpa), 2) AS avg_cgpa
FROM departments d
LEFT JOIN students s ON d.dept_id = s.dept_id
GROUP BY d.dept_name;

-- 3. Create reusable view for high achievers
CREATE VIEW honors_students AS
SELECT full_name, cgpa FROM students WHERE cgpa >= 8.75;
""",
    },
    {
        "title": "Data Structures Lab — Stack, Queue & Binary Search (C++)",
        "category": "practical",
        "subject": "Data Structures",
        "semester": "Sem 3",
        "year": "2025",
        "description": "Clean C++ lab implementation of Iterative Binary Search, Stack using array, and balanced parentheses verification with comments.",
        "author": "Devansh Joshi",
        "file_type": "CPP",
        "filename": "dsa_lab_programs.cpp",
        "content": """// Notezy Practical File: Data Structures Lab (C++)
#include <iostream>
#include <stack>
#include <vector>
using namespace std;

// Practical 1: Iterative Binary Search - O(log n)
int binarySearch(const vector<int>& arr, int target) {
    int low = 0, high = static_cast<int>(arr.size()) - 1;
    while (low <= high) {
        int mid = low + (high - low) / 2;
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return -1;
}

// Practical 2: Check Balanced Parentheses using Stack
bool isBalanced(const string& expr) {
    stack<char> st;
    for (char ch : expr) {
        if (ch == '(' || ch == '{' || ch == '[') {
            st.push(ch);
        } else if (ch == ')' || ch == '}' || ch == ']') {
            if (st.empty()) return false;
            char top = st.top();
            st.pop();
            if ((ch == ')' && top != '(') ||
                (ch == '}' && top != '{') ||
                (ch == ']' && top != '[')) {
                return false;
            }
        }
    }
    return st.empty();
}

int main() {
    vector<int> nums = {5, 12, 19, 27, 34, 48, 60};
    cout << "Index of 27: " << binarySearch(nums, 27) << endl;
    cout << "Balanced {[()]}? " << (isBalanced("{[()]}") ? "Yes" : "No") << endl;
    cout << "Balanced {[(])}? " << (isBalanced("{[(])}") ? "Yes" : "No") << endl;
    return 0;
}
""",
    },
    {
        "title": "Web Development — Responsive Flexbox & Grid Cheat Sheet",
        "category": "practical",
        "subject": "Web Development",
        "semester": "Sem 3",
        "year": "2026",
        "description": "Practical HTML/CSS starter snippets for responsive navigation bars, card grids, media queries, and accessible forms.",
        "author": "Meera Iyer",
        "file_type": "MD",
        "filename": "webdev_css_cheatsheet.md",
        "content": """# Web Development — Responsive Flexbox & Grid Cheat Sheet

## 1. Center Anything with Flexbox
```css
.center {
  display: flex;
  align-items: center;
  justify-content: center;
}
```

## 2. Auto-Responsive Card Grid (No Extra Media Queries!)
```css
.card-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 20px;
}
```

## 3. Sticky Frosted Navbar
```css
.navbar {
  position: sticky;
  top: 0;
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(12px);
}
```

## 4. Clean Mobile Breakpoint
```css
@media (max-width: 768px) {
  .two-col { grid-template-columns: 1fr; }
}
```
""",
    },
    {
        "title": "Discrete Mathematics — Logic, Graphs & Recurrence Notes",
        "category": "notes",
        "subject": "Discrete Mathematics",
        "semester": "Sem 3",
        "year": "2025",
        "description": "Summary of propositional logic laws, mathematical induction, pigeonhole principle, Euler/Hamilton paths, and recurrence relations.",
        "author": "Aarav Sharma",
        "file_type": "MD",
        "filename": "discrete_math_summary.md",
        "content": """# Discrete Mathematics — Quick Revision Notes

## 1. Propositional Logic Laws
- De Morgan's: ~(p AND q) === ~p OR ~q | ~(p OR q) === ~p AND ~q
- Implication: p -> q === ~p OR q
- Contrapositive: p -> q === ~q -> ~p

## 2. Pigeonhole Principle
If n items are placed into m containers with n > m, at least one container holds at least ceil(n/m) items.

## 3. Graph Theory Essentials
- Handshaking Lemma: Sum of vertex degrees = 2 * |E|
- Eulerian Circuit: Connected graph where every vertex has even degree.
- Tree with n vertices always has exactly n - 1 edges.
""",
    },
]


# ---------------------------------------------------------------------------
# Database Helpers
# ---------------------------------------------------------------------------
def get_db() -> sqlite3.Connection:
    if "db" not in g:
        conn = sqlite3.connect(DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(_exc=None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """Create SQLite schema and seed sample resources if empty."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            department TEXT DEFAULT 'Computer Science',
            semester TEXT DEFAULT 'Sem 4',
            created_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS resources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL CHECK(category IN ('notes', 'pyq', 'practical')),
            subject TEXT NOT NULL,
            semester TEXT NOT NULL,
            year TEXT NOT NULL,
            description TEXT NOT NULL,
            author TEXT NOT NULL,
            file_type TEXT NOT NULL,
            filename TEXT NOT NULL,
            original_name TEXT NOT NULL,
            file_size INTEGER NOT NULL DEFAULT 0,
            downloads INTEGER NOT NULL DEFAULT 0,
            user_id INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS bookmarks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            resource_id INTEGER NOT NULL,
            created_at TEXT NOT NULL,
            UNIQUE(user_id, resource_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS download_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            resource_id INTEGER NOT NULL,
            downloaded_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
            FOREIGN KEY (resource_id) REFERENCES resources(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS contact_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        """
    )

    count = conn.execute("SELECT COUNT(*) FROM resources").fetchone()[0]
    if count == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        base_downloads = [184, 152, 139, 118, 210, 176, 129, 164, 145, 133, 121, 98]
        for idx, item in enumerate(SAMPLE_RESOURCES):
            file_path = UPLOAD_FOLDER / item["filename"]
            content_bytes = item["content"].encode("utf-8")
            file_path.write_bytes(content_bytes)
            conn.execute(
                """
                INSERT INTO resources (
                    title, category, subject, semester, year, description,
                    author, file_type, filename, original_name, file_size,
                    downloads, user_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, NULL, ?)
                """,
                (
                    item["title"],
                    item["category"],
                    item["subject"],
                    item["semester"],
                    item["year"],
                    item["description"],
                    item["author"],
                    item["file_type"],
                    item["filename"],
                    item["filename"],
                    len(content_bytes),
                    base_downloads[idx % len(base_downloads)],
                    now,
                ),
            )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Security & Template Helpers
# ---------------------------------------------------------------------------
def get_csrf_token() -> str:
    token = session.get("csrf_token")
    if not token:
        token = secrets.token_hex(24)
        session["csrf_token"] = token
    return token


def verify_csrf() -> bool:
    expected = session.get("csrf_token")
    provided = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    return bool(expected and provided and secrets.compare_digest(expected, provided))


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def format_size(num_bytes: int) -> str:
    if num_bytes < 1024:
        return f"{num_bytes} B"
    if num_bytes < 1024 * 1024:
        return f"{num_bytes / 1024:.1f} KB"
    return f"{num_bytes / (1024 * 1024):.2f} MB"


def get_current_user():
    user_id = session.get("user_id")
    if not user_id:
        return None
    return get_db().execute(
        "SELECT id, full_name, email, department, semester, created_at FROM users WHERE id = ?",
        (user_id,),
    ).fetchone()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please log in to access that feature.", "warning")
            return redirect(url_for("login", next=request.path))
        return view(*args, **kwargs)

    return wrapped


@app.context_processor
def inject_globals():
    user = get_current_user()
    bookmark_ids = set()
    if user:
        rows = get_db().execute(
            "SELECT resource_id FROM bookmarks WHERE user_id = ?", (user["id"],)
        ).fetchall()
        bookmark_ids = {r["resource_id"] for r in rows}
    return {
        "current_user": user,
        "bookmark_ids": bookmark_ids,
        "csrf_token": get_csrf_token(),
        "subjects": SUBJECTS,
        "semesters": SEMESTERS,
        "format_size": format_size,
        "current_year": datetime.now().year,
    }


def query_resources(search="", category="", subject="", semester="", sort="popular"):
    sql = "SELECT * FROM resources WHERE 1=1"
    params = []

    if search:
        like = f"%{search}%"
        sql += " AND (title LIKE ? OR subject LIKE ? OR description LIKE ? OR author LIKE ? OR year LIKE ?)"
        params.extend([like, like, like, like, like])
    if category in {"notes", "pyq", "practical"}:
        sql += " AND category = ?"
        params.append(category)
    if subject:
        sql += " AND subject = ?"
        params.append(subject)
    if semester:
        sql += " AND semester = ?"
        params.append(semester)

    order_map = {
        "popular": "downloads DESC, id DESC",
        "newest": "id DESC",
        "title": "title ASC",
    }
    sql += f" ORDER BY {order_map.get(sort, 'downloads DESC, id DESC')}"
    return get_db().execute(sql, params).fetchall()


# ---------------------------------------------------------------------------
# Page Routes
# ---------------------------------------------------------------------------
@app.route("/")
def index():
    db = get_db()
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip().lower()
    subject = request.args.get("subject", "").strip()
    semester = request.args.get("semester", "").strip()
    sort = request.args.get("sort", "popular").strip()

    all_notes = query_resources(category="notes")
    all_pyqs = query_resources(category="pyq")
    all_practicals = query_resources(category="practical")

    filtered_resources = query_resources(
        search=q, category=category, subject=subject, semester=semester, sort=sort
    )

    stats = {
        "notes_count": db.execute("SELECT COUNT(*) FROM resources WHERE category = 'notes'").fetchone()[0],
        "pyq_count": db.execute("SELECT COUNT(*) FROM resources WHERE category = 'pyq'").fetchone()[0],
        "practical_count": db.execute("SELECT COUNT(*) FROM resources WHERE category = 'practical'").fetchone()[0],
        "total_downloads": db.execute("SELECT COALESCE(SUM(downloads), 0) FROM resources").fetchone()[0],
        "students_count": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
    }

    return render_template(
        "index.html",
        notes=all_notes,
        pyqs=all_pyqs,
        practicals=all_practicals,
        filtered_resources=filtered_resources,
        stats=stats,
        active_filters={
            "q": q,
            "category": category,
            "subject": subject,
            "semester": semester,
            "sort": sort,
        },
        has_filters=any([q, category, subject, semester]),
    )


@app.route("/about")
def about():
    db = get_db()
    stats = {
        "total_resources": db.execute("SELECT COUNT(*) FROM resources").fetchone()[0],
        "total_downloads": db.execute("SELECT COALESCE(SUM(downloads), 0) FROM resources").fetchone()[0],
        "subjects_count": db.execute("SELECT COUNT(DISTINCT subject) FROM resources").fetchone()[0],
        "students_count": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
    }
    return render_template("about.html", stats=stats)


@app.route("/contact", methods=["GET", "POST"])
def contact():
    if request.method == "POST":
        if not verify_csrf():
            flash("Invalid form session token. Please try again.", "error")
            return redirect(url_for("contact"))

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if len(name) < 2 or "@" not in email or not subject or len(message) < 10:
            flash("Please complete all fields with a valid email and message (10+ characters).", "error")
            return render_template("contact.html", form_data=request.form), 400

        db = get_db()
        db.execute(
            """
            INSERT INTO contact_messages (name, email, subject, message, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (name, email, subject, message, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        db.commit()
        flash("Thank you for reaching out! Your message has been saved.", "success")
        return redirect(url_for("contact"))

    return render_template("contact.html", form_data={})


@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        if not verify_csrf():
            flash("Invalid form token. Please refresh and try again.", "error")
            return redirect(url_for("register"))

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        department = request.form.get("department", "Computer Science").strip()
        semester = request.form.get("semester", "Sem 4").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if len(full_name) < 2:
            flash("Please enter your full name.", "error")
            return render_template("register.html", form_data=request.form), 400
        if "@" not in email or "." not in email.split("@")[-1]:
            flash("Please enter a valid college email address.", "error")
            return render_template("register.html", form_data=request.form), 400
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "error")
            return render_template("register.html", form_data=request.form), 400
        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("register.html", form_data=request.form), 400

        db = get_db()
        existing = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if existing:
            flash("An account with this email already exists. Please log in.", "warning")
            return redirect(url_for("login"))

        pw_hash = generate_password_hash(password)
        cur = db.execute(
            """
            INSERT INTO users (full_name, email, password_hash, department, semester, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (full_name, email, pw_hash, department, semester, datetime.now().strftime("%Y-%m-%d %H:%M")),
        )
        db.commit()

        session.clear()
        session["user_id"] = cur.lastrowid
        session["csrf_token"] = secrets.token_hex(24)
        flash(f"Welcome to Notezy, {full_name}! Your student account is ready.", "success")
        return redirect(url_for("dashboard"))

    return render_template("register.html", form_data={})


@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("user_id"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        if not verify_csrf():
            flash("Invalid form token. Please refresh and try again.", "error")
            return redirect(url_for("login"))

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = get_db().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()

        if not user or not check_password_hash(user["password_hash"], password):
            flash("Invalid email or password. Please try again.", "error")
            return render_template("login.html", email=email), 401

        session.clear()
        session["user_id"] = user["id"]
        session["csrf_token"] = secrets.token_hex(24)
        flash(f"Welcome back, {user['full_name']}!", "success")

        next_url = request.args.get("next", "")
        if next_url.startswith("/") and not next_url.startswith("//"):
            return redirect(next_url)
        return redirect(url_for("dashboard"))

    return render_template("login.html", email="")


@app.route("/logout", methods=["POST"])
def logout():
    if verify_csrf():
        session.clear()
        flash("You have been logged out.", "success")
    return redirect(url_for("index"))


@app.route("/dashboard")
@login_required
def dashboard():
    db = get_db()
    uid = session["user_id"]

    my_uploads = db.execute(
        "SELECT * FROM resources WHERE user_id = ? ORDER BY id DESC", (uid,)
    ).fetchall()

    saved_resources = db.execute(
        """
        SELECT r.* FROM resources r
        INNER JOIN bookmarks b ON b.resource_id = r.id
        WHERE b.user_id = ?
        ORDER BY b.id DESC
        """,
        (uid,),
    ).fetchall()

    recent_downloads = db.execute(
        """
        SELECT r.id, r.title, r.subject, r.category, r.file_type, d.downloaded_at
        FROM download_history d
        INNER JOIN resources r ON r.id = d.resource_id
        WHERE d.user_id = ?
        ORDER BY d.id DESC
        LIMIT 10
        """,
        (uid,),
    ).fetchall()

    total_upload_downloads = sum(r["downloads"] for r in my_uploads)
    return render_template(
        "dashboard.html",
        my_uploads=my_uploads,
        saved_resources=saved_resources,
        recent_downloads=recent_downloads,
        total_upload_downloads=total_upload_downloads,
    )


# ---------------------------------------------------------------------------
# Upload, Download, Preview & Delete Routes
# ---------------------------------------------------------------------------
@app.route("/upload", methods=["POST"])
@login_required
def upload_resource():
    if not verify_csrf():
        flash("Invalid form session token. Please try again.", "error")
        return redirect(request.referrer or url_for("index"))

    title = request.form.get("title", "").strip()
    category = request.form.get("category", "notes").strip().lower()
    subject = request.form.get("subject", "").strip()
    semester = request.form.get("semester", "Sem 4").strip()
    year = request.form.get("year", str(datetime.now().year)).strip()
    description = request.form.get("description", "").strip()
    uploaded = request.files.get("file")

    if category not in {"notes", "pyq", "practical"}:
        flash("Please choose a valid category.", "error")
        return redirect(request.referrer or url_for("index"))
    if len(title) < 3 or not subject or len(description) < 8:
        flash("Please enter a title, subject, and short description (8+ chars).", "error")
        return redirect(request.referrer or url_for("index"))
    if not uploaded or not uploaded.filename:
        flash("Please attach a study file to upload.", "error")
        return redirect(request.referrer or url_for("index"))
    if not allowed_file(uploaded.filename):
        flash("Unsupported file type. Allowed: PDF, TXT, MD, DOC, DOCX, PPT, PPTX, code files, ZIP.", "error")
        return redirect(request.referrer or url_for("index"))

    original_name = secure_filename(uploaded.filename)
    ext = original_name.rsplit(".", 1)[1].lower()
    stored_name = f"{uuid.uuid4().hex[:12]}_{original_name}"
    dest = UPLOAD_FOLDER / stored_name
    uploaded.save(dest)
    size = dest.stat().st_size

    user = get_current_user()
    db = get_db()
    db.execute(
        """
        INSERT INTO resources (
            title, category, subject, semester, year, description,
            author, file_type, filename, original_name, file_size,
            downloads, user_id, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?, ?)
        """,
        (
            title,
            category,
            subject,
            semester,
            year[:4] if year else str(datetime.now().year),
            description,
            user["full_name"] if user else "Student",
            ext.upper(),
            stored_name,
            original_name,
            size,
            session["user_id"],
            datetime.now().strftime("%Y-%m-%d %H:%M"),
        ),
    )
    db.commit()
    flash(f'"{title}" uploaded successfully!', "success")
    return redirect(url_for("dashboard"))


@app.route("/download/<int:resource_id>")
def download_resource(resource_id: int):
    db = get_db()
    row = db.execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if not row:
        abort(404)

    file_path = (UPLOAD_FOLDER / row["filename"]).resolve()
    if UPLOAD_FOLDER.resolve() not in file_path.parents or not file_path.exists():
        flash("Sorry, this file is currently unavailable.", "error")
        return redirect(url_for("index"))

    db.execute("UPDATE resources SET downloads = downloads + 1 WHERE id = ?", (resource_id,))
    db.execute(
        "INSERT INTO download_history (user_id, resource_id, downloaded_at) VALUES (?, ?, ?)",
        (session.get("user_id"), resource_id, datetime.now().strftime("%Y-%m-%d %H:%M")),
    )
    db.commit()

    return send_from_directory(
        UPLOAD_FOLDER,
        row["filename"],
        as_attachment=True,
        download_name=row["original_name"],
    )


@app.route("/resource/<int:resource_id>/delete", methods=["POST"])
@login_required
def delete_resource(resource_id: int):
    if not verify_csrf():
        flash("Invalid request token.", "error")
        return redirect(url_for("dashboard"))

    db = get_db()
    row = db.execute(
        "SELECT * FROM resources WHERE id = ? AND user_id = ?",
        (resource_id, session["user_id"]),
    ).fetchone()
    if not row:
        flash("Resource not found or you do not have permission to delete it.", "error")
        return redirect(url_for("dashboard"))

    file_path = (UPLOAD_FOLDER / row["filename"]).resolve()
    if UPLOAD_FOLDER.resolve() in file_path.parents and file_path.exists():
        file_path.unlink(missing_ok=True)

    db.execute("DELETE FROM resources WHERE id = ?", (resource_id,))
    db.commit()
    flash(f'Deleted "{row["title"]}".', "success")
    return redirect(url_for("dashboard"))


# ---------------------------------------------------------------------------
# JSON API Endpoints (for Live Search, Preview Modal, Bookmarks)
# ---------------------------------------------------------------------------
@app.route("/api/resources")
def api_resources():
    rows = query_resources(
        search=request.args.get("q", "").strip(),
        category=request.args.get("category", "").strip().lower(),
        subject=request.args.get("subject", "").strip(),
        semester=request.args.get("semester", "").strip(),
        sort=request.args.get("sort", "popular").strip(),
    )
    uid = session.get("user_id")
    bookmarked = set()
    if uid:
        b_rows = get_db().execute(
            "SELECT resource_id FROM bookmarks WHERE user_id = ?", (uid,)
        ).fetchall()
        bookmarked = {r["resource_id"] for r in b_rows}

    return jsonify([
        {
            "id": r["id"],
            "title": r["title"],
            "category": r["category"],
            "subject": r["subject"],
            "semester": r["semester"],
            "year": r["year"],
            "description": r["description"],
            "author": r["author"],
            "file_type": r["file_type"],
            "file_size": format_size(r["file_size"]),
            "downloads": r["downloads"],
            "created_at": r["created_at"],
            "bookmarked": r["id"] in bookmarked,
            "download_url": url_for("download_resource", resource_id=r["id"]),
        }
        for r in rows
    ])


@app.route("/api/resources/<int:resource_id>/preview")
def api_preview_resource(resource_id: int):
    row = get_db().execute("SELECT * FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if not row:
        return jsonify({"error": "Not found"}), 404

    preview_text = ""
    is_text = row["file_type"].lower() in {"md", "txt", "py", "c", "cpp", "java", "js", "html", "css", "sql"}
    file_path = (UPLOAD_FOLDER / row["filename"]).resolve()
    if is_text and UPLOAD_FOLDER.resolve() in file_path.parents and file_path.exists():
        preview_text = file_path.read_text(encoding="utf-8", errors="replace")[:4500]
    else:
        preview_text = (
            f"Binary document ({row['file_type']}, {format_size(row['file_size'])}). "
            "Click Download to open the full file on your device."
        )

    is_bookmarked = False
    if session.get("user_id"):
        is_bookmarked = bool(
            get_db().execute(
                "SELECT 1 FROM bookmarks WHERE user_id = ? AND resource_id = ?",
                (session["user_id"], resource_id),
            ).fetchone()
        )

    return jsonify(
        {
            "id": row["id"],
            "title": row["title"],
            "category": row["category"],
            "subject": row["subject"],
            "semester": row["semester"],
            "year": row["year"],
            "description": row["description"],
            "author": row["author"],
            "file_type": row["file_type"],
            "file_size": format_size(row["file_size"]),
            "downloads": row["downloads"],
            "preview_text": preview_text,
            "is_code": row["file_type"].lower() in {"py", "c", "cpp", "java", "js", "html", "css", "sql"},
            "bookmarked": is_bookmarked,
            "download_url": url_for("download_resource", resource_id=row["id"]),
        }
    )


@app.route("/api/bookmarks/<int:resource_id>", methods=["POST"])
def api_toggle_bookmark(resource_id: int):
    if not session.get("user_id"):
        return jsonify({"error": "login_required", "message": "Please log in to bookmark study materials."}), 401
    if not verify_csrf():
        return jsonify({"error": "invalid_csrf", "message": "Session token mismatch. Refresh the page."}), 403

    db = get_db()
    exists = db.execute("SELECT id FROM resources WHERE id = ?", (resource_id,)).fetchone()
    if not exists:
        return jsonify({"error": "not_found"}), 404

    existing = db.execute(
        "SELECT id FROM bookmarks WHERE user_id = ? AND resource_id = ?",
        (session["user_id"], resource_id),
    ).fetchone()

    if existing:
        db.execute("DELETE FROM bookmarks WHERE id = ?", (existing["id"],))
        db.commit()
        return jsonify({"bookmarked": False, "message": "Removed from your saved list."})

    db.execute(
        "INSERT INTO bookmarks (user_id, resource_id, created_at) VALUES (?, ?, ?)",
        (session["user_id"], resource_id, datetime.now().strftime("%Y-%m-%d %H:%M")),
    )
    db.commit()
    return jsonify({"bookmarked": True, "message": "Saved to your Student Dashboard!"})


@app.errorhandler(413)
def file_too_large(_err):
    flash("File is too large. Maximum allowed upload size is 16 MB.", "error")
    return redirect(request.referrer or url_for("index"))


@app.errorhandler(404)
def page_not_found(_err):
    return render_template("about.html", not_found=True, stats={
        "total_resources": get_db().execute("SELECT COUNT(*) FROM resources").fetchone()[0],
        "total_downloads": get_db().execute("SELECT COALESCE(SUM(downloads), 0) FROM resources").fetchone()[0],
        "subjects_count": get_db().execute("SELECT COUNT(DISTINCT subject) FROM resources").fetchone()[0],
        "students_count": get_db().execute("SELECT COUNT(*) FROM users").fetchone()[0],
    }), 404


# Ensure DB & sample files exist immediately when imported or run directly
init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
