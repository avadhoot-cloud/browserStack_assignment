import pytest
import sys
import os

# Ensure parent dir is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from analyzer import TextAnalyzer

def test_analyze_headers_empty():
    analyzer = TextAnalyzer()
    assert analyzer.analyze_headers([]) == {}

def test_analyze_headers_basic():
    analyzer = TextAnalyzer()
    headers = ["The quick brown fox", "Jumped over the lazy dog"]
    # Stop words: the, over. Included: quick, brown, fox, jumped, lazy, dog
    result = analyzer.analyze_headers(headers)
    assert result['quick'] == 1
    assert result['fox'] == 1
    assert 'the' not in result

def test_analyze_headers_frequency():
    analyzer = TextAnalyzer()
    headers = ["Data science is great", "Data analysis is fun"]
    result = analyzer.analyze_headers(headers)
    assert result['data'] == 2
    assert result['science'] == 1

def test_format_report():
    analyzer = TextAnalyzer()
    counts = {'apple': 5, 'banana': 2}
    report = analyzer.format_report(counts)
    assert "apple: 5" in report
    assert "banana: 2" in report
