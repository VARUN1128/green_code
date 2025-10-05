#!/usr/bin/env python3
"""
Green Code Analyzer - A static analysis tool for eco-optimization of Python code.

This tool analyzes Python code for performance and efficiency improvements
that can reduce computational carbon footprint.

Author: Green Code Analyzer
Version: 1.0.0
Python: 3.8+
"""

import ast
import sys
import os
from pathlib import Path
from typing import Dict, List, Tuple, Set, Optional
from dataclasses import dataclass
from colorama import init, Fore, Back, Style

# Initialize colorama for cross-platform colored output
init(autoreset=True)


@dataclass
class CodeMetrics:
    """Data class to store code analysis metrics."""
    loops: int = 0
    nested_loops: int = 0
    max_nesting_depth: int = 0
    function_calls: int = 0
    has_recursion: bool = False
    list_comprehensions: int = 0
    generator_expressions: int = 0
    imports: int = 0
    unused_imports: int = 0
    total_lines: int = 0


@dataclass
class OptimizationSuggestion:
    """Data class to store optimization suggestions."""
    category: str
    description: str
    impact: str
    code_example: str


class CodeAnalyzer:
    """Analyzes Python code using AST for static analysis."""
    
    def __init__(self):
        """Initialize the code analyzer."""
        self.metrics = CodeMetrics()
        self.imports = set()
        self.used_names = set()
        self.function_definitions = set()
        
    def analyze_file(self, file_path: str) -> CodeMetrics:
        """
        Analyze a Python file and return metrics.
        
        Args:
            file_path: Path to the Python file to analyze
            
        Returns:
            CodeMetrics object containing analysis results
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                content = file.read()
                self.metrics.total_lines = len(content.splitlines())
                
            tree = ast.parse(content)
            self._analyze_ast(tree)
            self._detect_unused_imports()
            return self.metrics
            
        except FileNotFoundError:
            print(f"{Fore.RED}Error: File '{file_path}' not found.")
            sys.exit(1)
        except SyntaxError as e:
            print(f"{Fore.RED}Error: Syntax error in file '{file_path}': {e}")
            sys.exit(1)
        except Exception as e:
            print(f"{Fore.RED}Error: Failed to analyze file '{file_path}': {e}")
            sys.exit(1)
    
    def _analyze_ast(self, tree: ast.AST) -> None:
        """
        Analyze the AST tree to extract metrics.
        
        Args:
            tree: Python AST tree
        """
        for node in ast.walk(tree):
            self._process_node(node)
    
    def _process_node(self, node: ast.AST) -> None:
        """
        Process individual AST nodes to extract metrics.
        
        Args:
            node: AST node to process
        """
        if isinstance(node, ast.For):
            self.metrics.loops += 1
            self._analyze_loop_nesting(node)
        elif isinstance(node, ast.While):
            self.metrics.loops += 1
            self._analyze_loop_nesting(node)
        elif isinstance(node, ast.Call):
            self.metrics.function_calls += 1
            self._check_recursion(node)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                self.imports.add(alias.name)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                self.imports.add(node.module)
        elif isinstance(node, ast.ListComp):
            self.metrics.list_comprehensions += 1
        elif isinstance(node, ast.GeneratorExp):
            self.metrics.generator_expressions += 1
        elif isinstance(node, ast.FunctionDef):
            self.function_definitions.add(node.name)
        elif isinstance(node, ast.Name):
            self.used_names.add(node.id)
    
    def _analyze_loop_nesting(self, loop_node: ast.AST) -> None:
        """
        Analyze loop nesting depth.
        
        Args:
            loop_node: Loop node (For or While)
        """
        depth = self._get_nesting_depth(loop_node)
        if depth > 1:
            self.metrics.nested_loops += 1
        self.metrics.max_nesting_depth = max(self.metrics.max_nesting_depth, depth)
    
    def _get_nesting_depth(self, node: ast.AST, current_depth: int = 1) -> int:
        """
        Calculate the nesting depth of a loop.
        
        Args:
            node: AST node to analyze
            current_depth: Current nesting depth
            
        Returns:
            Maximum nesting depth found
        """
        max_depth = current_depth
        
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.For, ast.While)):
                max_depth = max(max_depth, self._get_nesting_depth(child, current_depth + 1))
        
        return max_depth
    
    def _check_recursion(self, call_node: ast.Call) -> None:
        """
        Check if a function call is recursive.
        
        Args:
            call_node: Function call node
        """
        if isinstance(call_node.func, ast.Name):
            func_name = call_node.func.id
            if func_name in self.function_definitions:
                self.metrics.has_recursion = True
    
    def _detect_unused_imports(self) -> None:
        """Detect unused imports by comparing with used names."""
        self.metrics.imports = len(self.imports)
        unused = self.imports - self.used_names
        self.metrics.unused_imports = len(unused)


class SuggestionEngine:
    """Generates optimization suggestions based on code analysis."""
    
    def __init__(self, metrics: CodeMetrics):
        """
        Initialize the suggestion engine.
        
        Args:
            metrics: Code analysis metrics
        """
        self.metrics = metrics
        self.suggestions = []
    
    def generate_suggestions(self) -> List[OptimizationSuggestion]:
        """
        Generate optimization suggestions based on metrics.
        
        Returns:
            List of optimization suggestions
        """
        self.suggestions = []
        
        self._suggest_loop_optimizations()
        self._suggest_generator_usage()
        self._suggest_import_cleanup()
        self._suggest_builtin_usage()
        
        return self.suggestions
    
    def _suggest_loop_optimizations(self) -> None:
        """Generate suggestions for loop optimizations."""
        if self.metrics.nested_loops > 0:
            self.suggestions.append(OptimizationSuggestion(
                category="Loop Optimization",
                description=f"Replace {self.metrics.nested_loops} nested loop(s) with vectorized operations",
                impact="High - Reduces computational complexity from O(n²) to O(n)",
                code_example="# Instead of:\nfor i in range(n):\n    for j in range(m):\n        result[i][j] = i + j\n\n# Use:\nresult = np.add.outer(range(n), range(m))"
            ))
        
        if self.metrics.loops > 5:
            self.suggestions.append(OptimizationSuggestion(
                category="Loop Reduction",
                description=f"Consider replacing {self.metrics.loops} loops with built-in functions",
                impact="Medium - Reduces loop overhead and improves readability",
                code_example="# Instead of:\nresult = []\nfor item in data:\n    if condition(item):\n        result.append(transform(item))\n\n# Use:\nresult = [transform(item) for item in data if condition(item)]"
            ))
    
    def _suggest_generator_usage(self) -> None:
        """Generate suggestions for generator usage."""
        if self.metrics.list_comprehensions > self.metrics.generator_expressions:
            self.suggestions.append(OptimizationSuggestion(
                category="Memory Efficiency",
                description="Use generator expressions instead of list comprehensions when possible",
                impact="Medium - Reduces memory usage for large datasets",
                code_example="# Instead of:\nresult = [x**2 for x in range(1000000)]\n\n# Use:\nresult = (x**2 for x in range(1000000))"
            ))
    
    def _suggest_import_cleanup(self) -> None:
        """Generate suggestions for import cleanup."""
        if self.metrics.unused_imports > 0:
            self.suggestions.append(OptimizationSuggestion(
                category="Code Cleanup",
                description=f"Remove {self.metrics.unused_imports} unused import(s)",
                impact="Low - Improves code clarity and reduces startup time",
                code_example="# Remove unused imports like:\n# import unused_module  # This line can be deleted"
            ))
    
    def _suggest_builtin_usage(self) -> None:
        """Generate suggestions for using built-in functions."""
        if self.metrics.loops > 3:
            self.suggestions.append(OptimizationSuggestion(
                category="Built-in Functions",
                description="Use built-in functions like map(), filter(), sum() instead of manual loops",
                impact="Medium - Leverages optimized C implementations",
                code_example="# Instead of:\ntotal = 0\nfor num in numbers:\n    total += num\n\n# Use:\ntotal = sum(numbers)"
            ))


class CarbonEstimator:
    """Estimates carbon footprint based on code complexity."""
    
    def __init__(self, metrics: CodeMetrics):
        """
        Initialize the carbon estimator.
        
        Args:
            metrics: Code analysis metrics
        """
        self.metrics = metrics
    
    def estimate_current_carbon(self) -> float:
        """
        Estimate current carbon footprint in kg CO2.
        
        Returns:
            Estimated carbon footprint in kg
        """
        estimated_seconds = (
            self.metrics.loops * 0.05 +
            self.metrics.nested_loops * 0.1 +
            self.metrics.function_calls * 0.01
        )
        return estimated_seconds * 0.0002
    
    def estimate_improved_carbon(self) -> float:
        """
        Estimate improved carbon footprint after optimizations.
        
        Returns:
            Estimated improved carbon footprint in kg
        """
        current = self.estimate_current_carbon()
        return current * 0.7  # 30% improvement
    
    def get_carbon_savings(self) -> Tuple[float, float]:
        """
        Calculate carbon savings in kg and percentage.
        
        Returns:
            Tuple of (savings_kg, savings_percentage)
        """
        current = self.estimate_current_carbon()
        improved = self.estimate_improved_carbon()
        savings_kg = current - improved
        savings_percentage = (savings_kg / current) * 100 if current > 0 else 0
        return savings_kg, savings_percentage


class GreenAnalyzer:
    """Main class that orchestrates the green code analysis."""
    
    def __init__(self):
        """Initialize the green analyzer."""
        self.analyzer = CodeAnalyzer()
        self.suggestion_engine = None
        self.carbon_estimator = None
    
    def analyze(self, file_path: str) -> None:
        """
        Perform complete analysis of a Python file.
        
        Args:
            file_path: Path to the Python file to analyze
        """
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}[GREEN] GREEN CODE ANALYZER [GREEN]")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.WHITE}Analyzing: {Fore.YELLOW}{file_path}")
        print()
        
        # Analyze the code
        metrics = self.analyzer.analyze_file(file_path)
        
        # Generate suggestions
        self.suggestion_engine = SuggestionEngine(metrics)
        suggestions = self.suggestion_engine.generate_suggestions()
        
        # Estimate carbon footprint
        self.carbon_estimator = CarbonEstimator(metrics)
        
        # Display results
        self._display_metrics(metrics)
        self._display_suggestions(suggestions)
        self._display_carbon_analysis()
    
    def _display_metrics(self, metrics: CodeMetrics) -> None:
        """
        Display code analysis metrics.
        
        Args:
            metrics: Code analysis metrics
        """
        print(f"{Fore.GREEN}[METRICS] CODE METRICS")
        print(f"{Fore.GREEN}{'-'*30}")
        print(f"{Fore.WHITE}Total Lines: {Fore.YELLOW}{metrics.total_lines}")
        print(f"{Fore.WHITE}Loops: {Fore.YELLOW}{metrics.loops}")
        print(f"{Fore.WHITE}Nested Loops: {Fore.YELLOW}{metrics.nested_loops}")
        print(f"{Fore.WHITE}Max Nesting Depth: {Fore.YELLOW}{metrics.max_nesting_depth}")
        print(f"{Fore.WHITE}Function Calls: {Fore.YELLOW}{metrics.function_calls}")
        print(f"{Fore.WHITE}Recursion Detected: {Fore.YELLOW}{'Yes' if metrics.has_recursion else 'No'}")
        print(f"{Fore.WHITE}List Comprehensions: {Fore.YELLOW}{metrics.list_comprehensions}")
        print(f"{Fore.WHITE}Generator Expressions: {Fore.YELLOW}{metrics.generator_expressions}")
        print(f"{Fore.WHITE}Imports: {Fore.YELLOW}{metrics.imports}")
        print(f"{Fore.WHITE}Unused Imports: {Fore.YELLOW}{metrics.unused_imports}")
        print()
    
    def _display_suggestions(self, suggestions: List[OptimizationSuggestion]) -> None:
        """
        Display optimization suggestions.
        
        Args:
            suggestions: List of optimization suggestions
        """
        if not suggestions:
            print(f"{Fore.GREEN}[OK] No optimization suggestions found!")
            print()
            return
        
        print(f"{Fore.GREEN}[SUGGESTIONS] OPTIMIZATION SUGGESTIONS")
        print(f"{Fore.GREEN}{'-'*40}")
        
        for i, suggestion in enumerate(suggestions, 1):
            print(f"{Fore.CYAN}{i}. {suggestion.category}")
            print(f"{Fore.WHITE}   {suggestion.description}")
            print(f"{Fore.YELLOW}   Impact: {suggestion.impact}")
            print(f"{Fore.MAGENTA}   Example:")
            print(f"{Fore.MAGENTA}   {suggestion.code_example}")
            print()
    
    def _display_carbon_analysis(self) -> None:
        """Display carbon footprint analysis."""
        current_carbon = self.carbon_estimator.estimate_current_carbon()
        improved_carbon = self.carbon_estimator.estimate_improved_carbon()
        savings_kg, savings_percentage = self.carbon_estimator.get_carbon_savings()
        
        print(f"{Fore.GREEN}[CARBON] CARBON FOOTPRINT ANALYSIS")
        print(f"{Fore.GREEN}{'-'*35}")
        print(f"{Fore.WHITE}Current Estimated Carbon: {Fore.RED}{current_carbon:.6f} kg CO2")
        print(f"{Fore.WHITE}Improved Estimated Carbon: {Fore.GREEN}{improved_carbon:.6f} kg CO2")
        print(f"{Fore.WHITE}Potential Savings: {Fore.GREEN}{savings_kg:.6f} kg CO2 ({savings_percentage:.1f}%)")
        print()
        
        # Convert to grams for better readability
        current_g = current_carbon * 1000
        improved_g = improved_carbon * 1000
        savings_g = savings_kg * 1000
        
        print(f"{Fore.WHITE}Current Estimated Carbon: {Fore.RED}{current_g:.3f} g CO2")
        print(f"{Fore.WHITE}Improved Estimated Carbon: {Fore.GREEN}{improved_g:.3f} g CO2")
        print(f"{Fore.WHITE}Potential Savings: {Fore.GREEN}{savings_g:.3f} g CO2 ({savings_percentage:.1f}%)")
        print()


def main():
    """Main entry point for the CLI tool."""
    if len(sys.argv) != 2:
        print(f"{Fore.RED}Usage: python green_analyzer.py <path_to_python_file>")
        print(f"{Fore.RED}Example: python green_analyzer.py my_script.py")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Validate file extension
    if not file_path.endswith('.py'):
        print(f"{Fore.RED}Error: File must have .py extension")
        sys.exit(1)
    
    # Validate file exists
    if not os.path.exists(file_path):
        print(f"{Fore.RED}Error: File '{file_path}' does not exist")
        sys.exit(1)
    
    # Perform analysis
    analyzer = GreenAnalyzer()
    analyzer.analyze(file_path)


if __name__ == "__main__":
    main()
