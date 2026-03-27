from src.extractor import EntityExtractor

def test_extract_cpf():
    extractor = EntityExtractor()
    text = "O CPF dele é 123.456.789-00."
    cpfs = extractor.extract_cpf(text)
    assert "123.456.789-00" in cpfs

def test_extract_cnpj():
    extractor = EntityExtractor()
    text = "Empresa CNPJ 12.345.678/0001-99"
    cnpjs = extractor.extract_cnpj(text)
    assert "12.345.678/0001-99" in cnpjs

def test_extract_amounts():
    extractor = EntityExtractor()
    text = "O valor é R$ 1.500,00"
    amounts = extractor.extract_amounts(text)
    assert any("1.500,00" in a for a in amounts)

def test_extract_names():
    extractor = EntityExtractor()
    # Using a name that spacy's pt_core_news_sm is likely to recognize as PER
    text = "Luiz Inácio Lula da Silva foi eleito."
    names = extractor.extract_names(text)
    # Check if a major part of the name was extracted
    assert any("Lula" in name or "Luiz" in name for name in names)
