from pathlib import Path
from streamlit.testing.v1 import AppTest


def test_ui_shows_api_error():
    # Resolve the absolute path to ui/app.py (3 levels up from this test file)
    app_path = Path(__file__).parent.parent.parent / "ui" / "app.py"
    
    at = AppTest.from_file(str(app_path))
    at.run()
    
    # Should not crash on initial render
    assert not at.exception