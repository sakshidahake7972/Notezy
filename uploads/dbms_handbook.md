# DBMS Normalization, SQL & Transactions Handbook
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
