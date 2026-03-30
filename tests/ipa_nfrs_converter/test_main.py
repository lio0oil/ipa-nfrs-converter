from unittest.mock import patch

from ipa_nfrs_converter.main import main


def test_main():
    """main 関数が run_cli を呼び出すことを検証"""
    with patch("ipa_nfrs_converter.main.run_cli") as mock_run:
        main()
        mock_run.assert_called_once()
