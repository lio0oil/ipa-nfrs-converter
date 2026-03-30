import pandas as pd

from ipa_nfrs_converter.domain.models import LargeCategory, MediumCategory, NFRRepository, Requirement, SmallCategory


class ExcelRepository(NFRRepository):
    """Excel ファイルからドメインオブジェクトを再構築する実装"""

    def __init__(self, file_path: str):
        self.file_path = file_path

    def fetch_all(self) -> list[LargeCategory]:
        df = pd.read_excel(self.file_path, sheet_name=1, header=None)

        # IPA 活用シートのシート構造に基づく固定値。
        # 最初の2行はヘッダー (区分等) のため、3行目 (インデックス2) からデータを開始する。
        start_row = 2
        data_df = df.iloc[start_row:].copy()

        # 大項目・中項目・小項目の結合セルを補完
        data_df[[1, 2, 3, 4]] = data_df[[1, 2, 3, 4]].ffill()

        large_categories = []
        current_large = None
        current_medium = None
        current_small = None

        for _, row in data_df.iterrows():
            # ID(A列)または要求内容(H列)が空の場合はスキップ
            req_id = str(row[0]).strip() if pd.notna(row[0]) else None
            requirement_text = str(row[7]).strip() if pd.notna(row[7]) else None

            if not req_id or not requirement_text:
                continue

            large_name = str(row[1]).strip()
            medium_name = str(row[2]).strip()
            small_name = str(row[3]).strip()
            small_desc = str(row[4]).strip()

            is_duplicate = pd.notna(row[5]) and any(m in str(row[5]) for m in ("○", "◎"))
            is_important = pd.notna(row[6]) and any(m in str(row[6]) for m in ("○", "◎"))
            requirement_text = str(row[7]).strip()

            levels = {}
            for i, col_idx in enumerate(range(8, 14)):
                val = row[col_idx]
                if pd.notna(val):
                    levels[f"L{i}"] = str(val)

            ops_cost = str(row[14]).strip() if pd.notna(row[14]) else None
            notes = str(row[15]).strip() if pd.notna(row[15]) else None

            requirement = Requirement(
                id=req_id,
                requirement=requirement_text,
                is_duplicate=is_duplicate,
                is_important=is_important,
                levels=levels,
                ops_cost_impact=ops_cost,
                notes=notes,
            )

            if not current_large or current_large.name != large_name:
                current_large = LargeCategory(name=large_name)
                large_categories.append(current_large)
                current_medium = None

            if not current_medium or current_medium.name != medium_name:
                current_medium = MediumCategory(name=medium_name)
                current_large.medium_categories.append(current_medium)
                current_small = None

            if not current_small or current_small.name != small_name:
                current_small = SmallCategory(name=small_name, description=small_desc)
                current_medium.small_categories.append(current_small)

            current_small.requirements.append(requirement)

        return large_categories
