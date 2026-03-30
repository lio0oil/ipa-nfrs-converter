from ipa_nfrs_converter.domain.models import NFROutputPort, NFRRepository


class ConvertNFRUseCase:
    """ユースケース: NFR グレードシートを変換する"""

    def __init__(self, repository: NFRRepository, output_ports: list[NFROutputPort]):
        self.repository = repository
        self.output_ports = output_ports

    def execute(self) -> None:
        # リポジトリからデータを取得 (ドメインオブジェクトのリスト)
        data = self.repository.fetch_all()

        # 各出力ポート (Markdown, JSON等) へデータを送信
        for port in self.output_ports:
            port.output(data)
