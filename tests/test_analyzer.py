import unittest
from app.services.analyzer import ContentAnalyzer

class TestContentAnalyzer(unittest.TestCase):
    def setUp(self): self.analyzer=ContentAnalyzer(top_keywords_limit=5)
    def test_clean_text_removes_url(self):
        result=self.analyzer.clean_text('Новина: https://example.com Технології!!!')
        self.assertNotIn('https://example.com', result); self.assertIn('технології', result)
    def test_analyze_technology_topic(self):
        result=self.analyzer.analyze('Штучний інтелект, API та цифрові технології активно обговорюються у соціальних мережах.')
        self.assertEqual(result.topic, 'Технології'); self.assertGreater(result.word_count, 0)
    def test_sentiment_negative(self):
        result=self.analyzer.analyze('Є проблема, ризик, загроза і небезпека для даних користувачів.')
        self.assertEqual(result.sentiment, 'негативна')

if __name__=='__main__': unittest.main()
