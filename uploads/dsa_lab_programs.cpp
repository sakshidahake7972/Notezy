// Notezy Practical File: Data Structures Lab (C++)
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
