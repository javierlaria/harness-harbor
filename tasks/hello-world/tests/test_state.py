from pathlib import Path

def test_hello_file_path():
    path = Path("/app/hello.txt")
    assert path.is_file(); f"File hello.txt does not exist"

def test_hello_file_content():
    path = Path("/app/hello.txt")
    content = path.read_text().strip()
    expected = "Hello, world!"
    assert content == expected; f"Expected {expected}, got {content}"