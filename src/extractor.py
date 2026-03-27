import re
import spacy

class EntityExtractor:
    def __init__(self):
        try:
            self.nlp = spacy.load("pt_core_news_sm")
        except:
            # Fallback if model not found for some reason
            self.nlp = None

    def extract_cpf(self, text):
        # CPF: 000.000.000-00 or 00000000000
        pattern = r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b'
        return list(set(re.findall(pattern, text)))

    def extract_cnpj(self, text):
        # CNPJ: 00.000.000/0000-00 or 00000000000000
        pattern = r'\b\d{2}\.?\d{3}\.?\d{3}/?\d{4}-?\d{2}\b'
        return list(set(re.findall(pattern, text)))

    def extract_amounts(self, text):
        # Currency: R$ 1.234,56 or R$ 1234.56
        pattern = r'R\$\s?[\d\.,]+'
        return list(set(re.findall(pattern, text)))

    def extract_names(self, text):
        if not self.nlp:
            return []
        doc = self.nlp(text)
        # Filter for PER (Person) entities
        names = [ent.text for ent in doc.ents if ent.label_ == "PER"]
        return list(set(names))

    def extract_all(self, text):
        if not text:
            return []

        entities = []

        for cpf in self.extract_cpf(text):
            entities.append({'type': 'CPF', 'value': cpf})

        for cnpj in self.extract_cnpj(text):
            entities.append({'type': 'CNPJ', 'value': cnpj})

        for amount in self.extract_amounts(text):
            entities.append({'type': 'AMOUNT', 'value': amount})

        for name in self.extract_names(text):
            entities.append({'type': 'NAME', 'value': name})

        return entities
