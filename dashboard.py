#!/usr/bin/env python3
"""
Green Code Analyzer Dashboard - Web interface for displaying analysis results
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import os
import sys
from pathlib import Path
import json
from datetime import datetime

# Import our green analyzer
from green_analyzer import GreenAnalyzer, CodeAnalyzer, SuggestionEngine, CarbonEstimator

app = Flask(__name__)

class DashboardAnalyzer:
    """Enhanced analyzer that returns structured data for the dashboard"""
    
    def __init__(self):
        self.analyzer = CodeAnalyzer()
        self.suggestion_engine = None
        self.carbon_estimator = None
    
    def analyze_file(self, file_path):
        """Analyze file and return structured data for dashboard"""
        try:
            # Analyze the code
            metrics = self.analyzer.analyze_file(file_path)
            
            # Generate suggestions
            self.suggestion_engine = SuggestionEngine(metrics)
            suggestions = self.suggestion_engine.generate_suggestions()
            
            # Estimate carbon footprint
            self.carbon_estimator = CarbonEstimator(metrics)
            
            # Structure data for dashboard
            analysis_data = {
                'file_path': file_path,
                'file_name': os.path.basename(file_path),
                'analysis_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'metrics': {
                    'total_lines': metrics.total_lines,
                    'loops': metrics.loops,
                    'nested_loops': metrics.nested_loops,
                    'max_nesting_depth': metrics.max_nesting_depth,
                    'function_calls': metrics.function_calls,
                    'has_recursion': metrics.has_recursion,
                    'list_comprehensions': metrics.list_comprehensions,
                    'generator_expressions': metrics.generator_expressions,
                    'imports': metrics.imports,
                    'unused_imports': metrics.unused_imports
                },
                'suggestions': [
                    {
                        'category': s.category,
                        'description': s.description,
                        'impact': s.impact,
                        'code_example': s.code_example
                    } for s in suggestions
                ],
                'carbon_analysis': {
                    'current_carbon_kg': self.carbon_estimator.estimate_current_carbon(),
                    'improved_carbon_kg': self.carbon_estimator.estimate_improved_carbon(),
                    'savings_kg': self.carbon_estimator.get_carbon_savings()[0],
                    'savings_percentage': self.carbon_estimator.get_carbon_savings()[1]
                }
            }
            
            return analysis_data
            
        except Exception as e:
            return {'error': str(e)}

dashboard_analyzer = DashboardAnalyzer()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/analyze', methods=['POST'])
def analyze_file():
    """Analyze a file and return results"""
    file_path = request.json.get('file_path', '')
    
    if not file_path:
        return jsonify({'error': 'No file path provided'}), 400
    
    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found'}), 404
    
    if not file_path.endswith('.py'):
        return jsonify({'error': 'File must be a Python file (.py)'}), 400
    
    # Reset analyzer for new analysis
    dashboard_analyzer.analyzer = CodeAnalyzer()
    
    # Perform analysis
    results = dashboard_analyzer.analyze_file(file_path)
    
    return jsonify(results)

@app.route('/files')
def list_files():
    """List available Python files in the current directory"""
    current_dir = os.getcwd()
    python_files = []
    
    for file in os.listdir(current_dir):
        if file.endswith('.py') and file != 'dashboard.py':
            file_path = os.path.join(current_dir, file)
            file_size = os.path.getsize(file_path)
            python_files.append({
                'name': file,
                'path': file_path,
                'size': file_size,
                'size_mb': round(file_size / (1024 * 1024), 2)
            })
    
    return jsonify(python_files)

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("🌱 Starting Green Code Analyzer Dashboard...")
    print("📊 Dashboard will be available at: http://localhost:5000")
    print("🔄 Press Ctrl+C to stop the server")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
