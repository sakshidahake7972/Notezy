# Data Structures & Algorithms — Complete Unit Notes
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
