import json
import os

from ipa_nfrs_converter.domain.models import LargeCategory, NFROutputPort


class JsonWriter(NFROutputPort):
    """JSON 形式でファイルに出力する実装"""

    def __init__(self, output_path: str):
        self.output_path = output_path

    def output(self, data: list[LargeCategory]) -> None:
        dict_data = [item.model_dump() for item in data]
        json_content = json.dumps(dict_data, indent=2, ensure_ascii=False, sort_keys=True)

        output_dir = os.path.dirname(self.output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(self.output_path, "w", encoding="utf-8") as f:
            f.write(json_content)
