import pytest
from unittest.mock import MagicMock, patch
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from runner import Runner
from translator import TranslatorService

@pytest.fixture
def mock_translator():
    with patch('runner.TranslatorService') as MockTranslator:
        instance = MockTranslator.return_value
        instance.translate_text.return_value = "Translated Title"
        yield instance

@pytest.fixture
def mock_scraper():
    with patch('runner.ElPaisScraper') as MockScraper:
        instance = MockScraper.return_value
        # Mock finding articles
        instance.get_articles.return_value = [
            {'title': 'Titulo Original', 'content': 'Contenido', 'image_url': 'http://example.com/img.jpg'}
        ]
        instance.save_image.return_value = "images/mock.jpg"
        yield instance

@patch('runner.webdriver')
def test_runner_flow(mock_webdriver, mock_scraper, mock_translator):
    """
    Tests the main orchestration logic with mocks to avoid actual browser/network calls.
    """
    # Setup mocks
    mock_driver = MagicMock()
    mock_webdriver.Chrome.return_value = mock_driver
    
    # Initialize Runner
    runner = Runner(use_browserstack=False, num_threads=1)
    
    # Run
    runner.run()
    
    # Verify interactions
    # 1. Scraper was instantiated and used
    mock_scraper.navigate_to_opinion.assert_called_once()
    mock_scraper.get_articles.assert_called_once()
    
    # 2. Translator was called
    # Note: Runner instantiates TranslatorService internally, so we need to verify the instance used in Runner matches our mock 
    # OR we rely on the patching of the class in runner.py
    
    # Since we patched runner.TranslatorService, the runner.translator should be our mock instance
    # However, runner is instantiated inside the test, after the patch is active.
    
    # Just verify output logic conceptually (in a real test we'd capture stdout or check state)
    assert runner.translator.translate_text.call_count == 1
    
