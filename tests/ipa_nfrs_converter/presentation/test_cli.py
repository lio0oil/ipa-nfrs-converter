from unittest.mock import MagicMock, patch

from ipa_nfrs_converter.presentation.cli import run_cli


@patch("sys.argv", ["ipa-nfrs-converter"])
@patch("os.path.exists")
@patch("ipa_nfrs_converter.presentation.cli.ExcelRepository")
@patch("ipa_nfrs_converter.presentation.cli.MarkdownWriter")
@patch("ipa_nfrs_converter.presentation.cli.JsonWriter")
@patch("ipa_nfrs_converter.presentation.cli.ConvertNFRUseCase")
def test_run_cli_success(
    mock_use_case_cls,
    mock_json_writer_cls,
    mock_md_writer_cls,
    mock_repo_cls,
    mock_exists,
):
    """正常系のテスト: Excelファイルが存在し、変換が成功する場合"""
    mock_exists.return_value = True
    mock_use_case = MagicMock()
    mock_use_case_cls.return_value = mock_use_case

    # 実行
    run_cli()

    # インフラ層の初期化確認
    mock_repo_cls.assert_called_once_with("06_活用シート.xls")
    mock_md_writer_cls.assert_called_once()
    mock_json_writer_cls.assert_called_once()

    # ユースケースの初期化確認
    mock_use_case_cls.assert_called_once()
    # 実行の確認
    mock_use_case.execute.assert_called_once()


@patch("sys.argv", ["ipa-nfrs-converter"])
@patch("os.path.exists")
def test_run_cli_file_not_found(mock_exists):
    """異常系のテスト: Excelファイルが存在しない場合"""
    mock_exists.return_value = False

    with patch("sys.exit") as mock_exit:
        run_cli()
        mock_exit.assert_called_once_with(1)


@patch("sys.argv", ["ipa-nfrs-converter"])
@patch("os.path.exists")
@patch("ipa_nfrs_converter.presentation.cli.ExcelRepository")
def test_run_cli_exception(mock_repo_cls, mock_exists):
    """異常系のテスト: 実行中に例外が発生する場合"""
    mock_exists.return_value = True
    mock_repo_cls.side_effect = Exception("Test Error")

    with patch("sys.exit") as mock_exit:
        run_cli()
        mock_exit.assert_called_once_with(1)


@patch("sys.argv", ["ipa-nfrs-converter", "custom.xls"])
@patch("os.path.exists")
@patch("ipa_nfrs_converter.presentation.cli.ExcelRepository")
def test_run_cli_custom_input(mock_repo_cls, mock_exists):
    """正常系のテスト: コマンドライン引数で入力ファイルを指定する場合"""
    mock_exists.return_value = True

    with patch("ipa_nfrs_converter.presentation.cli.ConvertNFRUseCase"):
        run_cli()

    mock_repo_cls.assert_called_once_with("custom.xls")
