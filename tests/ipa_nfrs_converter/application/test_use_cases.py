from ipa_nfrs_converter.application.use_cases import ConvertNFRUseCase
from ipa_nfrs_converter.domain.models import LargeCategory, NFROutputPort, NFRRepository


def test_convert_nfr_use_case_execute(mocker):
    # Arrange: モックの作成
    mock_repo = mocker.Mock(spec=NFRRepository)
    mock_port1 = mocker.Mock(spec=NFROutputPort)
    mock_port2 = mocker.Mock(spec=NFROutputPort)

    # ダミーのドメインデータ
    dummy_data = [LargeCategory(name="Test")]
    mock_repo.fetch_all.return_value = dummy_data

    use_case = ConvertNFRUseCase(repository=mock_repo, output_ports=[mock_port1, mock_port2])

    # Act: 実行
    use_case.execute()

    # Assert: 期待される動作の検証
    mock_repo.fetch_all.assert_called_once()
    mock_port1.output.assert_called_once_with(dummy_data)
    mock_port2.output.assert_called_once_with(dummy_data)
