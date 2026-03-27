from src.sentiment import SentimentAnalyzer

def test_analyze_positive():
    analyzer = SentimentAnalyzer()
    score, label = analyzer.analyze("O resultado foi um sucesso e muito positivo.")
    assert label == "positive"
    assert score > 0

def test_analyze_negative():
    analyzer = SentimentAnalyzer()
    score, label = analyzer.analyze("Isso foi um erro péssimo e terrível.")
    assert label == "negative"
    assert score < 0

def test_analyze_neutral():
    analyzer = SentimentAnalyzer()
    score, label = analyzer.analyze("O céu é azul e o sol brilha.")
    assert label == "neutral"
    assert score == 0

def test_empty_text():
    analyzer = SentimentAnalyzer()
    score, label = analyzer.analyze("")
    assert label == "neutral"
    assert score == 0
