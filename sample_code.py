#!/usr/bin/env python3
"""
Sample Python code to test the Green Code Analyzer.

This file contains various patterns that the analyzer should detect:
- Multiple loops and nested loops
- Function calls
- List comprehensions
- Unused imports
- Recursive function
"""

import os
import sys
import json
import unused_module  # This import is never used
from pathlib import Path

def factorial(n):
    """Calculate factorial recursively."""
    if n <= 1:
        return 1
    return n * factorial(n - 1)  # Recursive call

def process_data(data_list):
    """Process data with multiple loops."""
    result = []
    
    # Simple loop
    for item in data_list:
        result.append(item * 2)
    
    # Nested loops
    matrix = [[0 for _ in range(5)] for _ in range(5)]
    for i in range(5):
        for j in range(5):
            matrix[i][j] = i + j
    
    # Another nested loop
    for row in matrix:
        for cell in row:
            if cell > 3:
                result.append(cell)
    
    return result

def inefficient_sum(numbers):
    """Inefficient way to sum numbers."""
    total = 0
    for num in numbers:
        total += num
    return total

def list_vs_generator():
    """Demonstrate list vs generator usage."""
    # List comprehension (creates full list in memory)
    squares_list = [x**2 for x in range(1000)]
    
    # Generator expression (lazy evaluation)
    squares_gen = (x**2 for x in range(1000))
    
    return squares_list, squares_gen

def main():
    """Main function with multiple operations."""
    data = [1, 2, 3, 4, 5]
    
    # Multiple function calls
    processed = process_data(data)
    fact_5 = factorial(5)
    total = inefficient_sum(data)
    squares = list_vs_generator()
    
    # More loops
    for i in range(10):
        print(f"Processing item {i}")
    
    # While loop
    counter = 0
    while counter < 5:
        print(f"Counter: {counter}")
        counter += 1
    
    print(f"Results: {processed}, {fact_5}, {total}")

if __name__ == "__main__":
    main()
