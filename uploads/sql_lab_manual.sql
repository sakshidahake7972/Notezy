-- Notezy Practical File: DBMS SQL Lab Manual (Semester 4)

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
