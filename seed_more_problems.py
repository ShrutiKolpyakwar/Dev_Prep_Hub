import sqlite3

DB_NAME = "devprep.db"

problems = [
    # 1. Contains Duplicate
    (
        "Contains Duplicate",
        "Given an integer array nums, return true if any value appears at least twice in the array, "
        "and return false if every element is distinct.",
        "Array",
        "Easy",
        "hashset,array",
        "1 <= nums.length <= 10^5, -10^9 <= nums[i] <= 10^9",
        "[1,2,3,1]",
        "true",
    ),

    # 2. Best Time to Buy and Sell Stock
    (
        "Best Time to Buy and Sell Stock",
        "You are given an array prices where prices[i] is the price of a stock on the ith day. "
        "You want to maximize your profit by choosing a single day to buy one stock and choosing a "
        "different day in the future to sell that stock. Return the maximum profit. If no profit, return 0.",
        "Array",
        "Easy",
        "two-pointer,sliding-window",
        "1 <= prices.length <= 10^5, 0 <= prices[i] <= 10^4",
        "[7,1,5,3,6,4]",
        "5",
    ),

    # 3. Valid Anagram
    (
        "Valid Anagram",
        "Given two strings s and t, return true if t is an anagram of s, and false otherwise.",
        "String",
        "Easy",
        "hashmap,string",
        "1 <= s.length, t.length <= 5 * 10^4",
        "s = 'anagram', t = 'nagaram'",
        "true",
    ),

    # 4. Valid Palindrome
    (
        "Valid Palindrome",
        "Given a string s, determine if it is a palindrome, considering only alphanumeric characters and ignoring cases.",
        "String",
        "Easy",
        "two-pointer,string",
        "1 <= s.length <= 2 * 10^5",
        "s = 'A man, a plan, a canal: Panama'",
        "true",
    ),

    # 5. Implement Queue using Stacks
    (
        "Implement Queue using Stacks",
        "Implement a first in first out (FIFO) queue using only two stacks.",
        "Stack",
        "Easy",
        "stack,queue,design",
        "Number of operations will be in the range [1, 1000].",
        "push(1), push(2), pop(), peek(), empty()",
        "1, 2, false",
    ),

    # 6. Min Stack
    (
        "Min Stack",
        "Design a stack that supports push, pop, top, and retrieving the minimum element in constant time.",
        "Stack",
        "Medium",
        "stack,design",
        "At most 3 * 10^4 calls will be made to push, pop, top, and getMin.",
        "push(-2), push(0), push(-3), getMin(), pop(), top(), getMin()",
        "-3, 0, -2",
    ),

    # 7. Binary Search
    (
        "Binary Search",
        "Given an array of integers nums which is sorted in ascending order, and an integer target, "
        "return the index of target if it exists, otherwise return -1.",
        "Array",
        "Easy",
        "binary-search",
        "1 <= nums.length <= 10^4, -10^4 < nums[i], target < 10^4",
        "nums = [-1,0,3,5,9,12], target = 9",
        "4",
    ),

    # 8. Merge Two Sorted Lists
    (
        "Merge Two Sorted Lists",
        "You are given the heads of two sorted linked lists list1 and list2. Merge the two lists into one sorted list.",
        "LinkedList",
        "Easy",
        "linked-list,merge",
        "The number of nodes in both lists is in the range [0, 50].",
        "list1 = [1,2,4], list2 = [1,3,4]",
        "[1,1,2,3,4,4]",
    ),

    # 9. Valid Parentheses
    (
        "Valid Parentheses",
        "Given a string s containing just the characters '(', ')', '{', '}', '[' and ']', determine if the input string is valid.",
        "Stack",
        "Easy",
        "stack,string",
        "1 <= s.length <= 10^4",
        "s = '()[]{}'",
        "true",
    ),

    # 10. Product of Array Except Self
    (
        "Product of Array Except Self",
        "Given an integer array nums, return an array answer such that answer[i] is equal to the product of all the elements of nums except nums[i].",
        "Array",
        "Medium",
        "prefix,suffix,array",
        "2 <= nums.length <= 10^5, -30 <= nums[i] <= 30",
        "[1,2,3,4]",
        "[24,12,8,6]",
    ),
]

def seed():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.cursor()

    for p in problems:
        # avoid inserting duplicates by title
        cur.execute("SELECT id FROM problems WHERE title = ?", (p[0],))
        existing = cur.fetchone()
        if existing:
            print(f"Skipping existing problem: {p[0]}")
            continue

        cur.execute(
            """
            INSERT INTO problems
            (title, description, topic, difficulty, tags, constraints, example_input, example_output)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            p,
        )
        print(f"Inserted: {p[0]}")

    conn.commit()
    conn.close()
    print("Done seeding extra problems!")

if __name__ == "__main__":
    seed()
