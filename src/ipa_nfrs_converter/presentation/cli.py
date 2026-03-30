import argparse
import os
import sys
import traceback

from ipa_nfrs_converter.application.use_cases import ConvertNFRUseCase
from ipa_nfrs_converter.infrastructure.excel_repository import ExcelRepository
from ipa_nfrs_converter.infrastructure.json_writer import JsonWriter
from ipa_nfrs_converter.infrastructure.md_writer import MarkdownWriter


def run_cli() -> None:
    parser = argparse.ArgumentParser(description="IPA 非機能要求グレード活用シートを変換するツール")
    parser.add_argument(
        "input", nargs="?", default="06_活用シート.xls", help="変換対象の Excel ファイルパス (デフォルト: 06_活用シート.xls)"
    )
    args = parser.parse_args()

    excel_file = args.input
    output_dir = "output"

    md_output = os.path.join(output_dir, "output.md")
    json_output = os.path.join(output_dir, "output.json")

    if not os.path.exists(excel_file):
        print(f"Error: {excel_file} not found.")
        sys.exit(1)

    try:
        # インフラ層のインスタンス化
        repository = ExcelRepository(excel_file)
        md_writer = MarkdownWriter(md_output)
        json_writer = JsonWriter(json_output)

        # ユースケースのインスタンス化 (依存性の注入)
        use_case = ConvertNFRUseCase(repository=repository, output_ports=[md_writer, json_writer])

        print(f"Parsing {excel_file}...")
        print(f"Exporting to {output_dir}/...")

        # 実行
        use_case.execute()

        print("Success!")
    except Exception as e:
        print(f"An error occurred: {e}")
        traceback.print_exc()
        sys.exit(1)
