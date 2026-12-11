from documind.ingestion import extract_text

def test_txt_extraction():
    assert extract_text(b"hello document","hello.txt")=="hello document"
