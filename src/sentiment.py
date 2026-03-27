class SentimentAnalyzer:
    def __init__(self):
        # A simple lexicon-based sentiment analysis for Portuguese
        # In a real-world scenario, you would use a more robust model or a library like 'leia-pt'
        self.positive_words = {
            'bom', 'ótimo', 'excelente', 'maravilhoso', 'feliz', 'sucesso', 'vitória', 'ganhou',
            'positivo', 'benefício', 'lucro', 'crescimento', 'melhor', 'fácil', 'seguro',
            'legal', 'bacana', 'perfeito', 'incrível', 'espetacular', 'vantagem', 'progresso'
        }
        self.negative_words = {
            'ruim', 'péssimo', 'horrível', 'triste', 'derrota', 'perdeu', 'negativo', 'prejuízo',
            'queda', 'pior', 'difícil', 'perigoso', 'crime', 'fraude', 'corrupção', 'roubo',
            'assalto', 'morte', 'violência', 'crise', 'inflação', 'problema', 'falha', 'erro'
        }

    def analyze(self, text):
        if not text:
            return 0.0, 'neutral'

        text = text.lower()
        words = text.split()

        pos_count = sum(1 for word in words if word in self.positive_words)
        neg_count = sum(1 for word in words if word in self.negative_words)

        total = pos_count + neg_count
        if total == 0:
            return 0.0, 'neutral'

        score = (pos_count - neg_count) / total

        if score > 0.05:
            label = 'positive'
        elif score < -0.05:
            label = 'negative'
        else:
            label = 'neutral'

        return float(score), label
