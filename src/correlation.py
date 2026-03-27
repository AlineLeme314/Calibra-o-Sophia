from collections import defaultdict

class CorrelationEngine:
    def __init__(self, database):
        self.db = database

    def get_correlations(self):
        """Finds articles that share common entities."""
        all_entities = self.db.get_all_entities()

        # Mapping from entity value to list of article IDs
        entity_to_articles = defaultdict(list)
        for ent in all_entities:
            # We focus on CPF, CNPJ, and NAME for correlation
            if ent['entity_type'] in ('CPF', 'CNPJ', 'NAME'):
                entity_to_articles[ent['entity_value']].append(ent['article_id'])

        # Filter for entities that appear in more than one article
        correlations = {}
        for entity_value, article_ids in entity_to_articles.items():
            if len(set(article_ids)) > 1:
                correlations[entity_value] = list(set(article_ids))

        return correlations

    def get_correlated_articles(self):
        """Returns articles grouped by common entities."""
        correlations = self.get_correlations()
        articles = {a['id']: a for a in self.db.get_articles()}

        correlated_groups = []
        for entity_value, article_ids in correlations.items():
            group_articles = [articles[aid] for aid in article_ids if aid in articles]
            correlated_groups.append({
                'entity': entity_value,
                'articles': group_articles
            })

        return correlated_groups
