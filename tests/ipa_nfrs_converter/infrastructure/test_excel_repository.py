import pandas as pd
import pytest

from ipa_nfrs_converter.infrastructure.excel_repository import ExcelRepository


@pytest.fixture
def temp_excel_file(tmp_path):
    """テスト用の一時的な Excel ファイルを作成するフィクスチャ"""
    file_path = tmp_path / "test_data.xlsx"

    # SPEC.md に基づく構造:
    # 0:ID, 1:大項目, 2:中項目, 3:小項目, 4:説明, 5:重複, 6:重要, 7:要求内容, 8-13:L0-L5, 14:運用コスト, 15:備考
    # 最初の2行はヘッダーとして無視される
    header = [["H1"] * 16, ["H2"] * 16]
    data = [
        # 有効なデータ行
        ["A.1.1.1", "大1", "中1", "小1", "説明1", "○", "◎", "内容1", "L0", "L1", "L2", "L3", "L4", "L5", "コスト1", "備考1"],
        # 結合セル (ffill) の検証用: 大・中・小・説明が空
        ["A.1.1.2", None, None, None, None, None, None, "内容2", None, None, None, None, None, None, None, None],
        # スキップ対象: IDが空
        [None, "大1", "中1", "小1", "説明1", None, None, "内容3", None, None, None, None, None, None, None, None],
        # スキップ対象: 内容が空
        ["A.1.1.3", "大1", "中1", "小1", "説明1", None, None, None, None, None, None, None, None, None, None, None],
    ]

    df = pd.DataFrame(header + data)
    # 2番目のシートに書き込む (sheet_name=1)
    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        pd.DataFrame().to_excel(writer, sheet_name="Dummy")
        df.to_excel(writer, sheet_name="Target", index=False, header=False)

    return str(file_path)


def test_fetch_all_basic_and_ffill(temp_excel_file):
    """基本パースと結合セル補完(ffill)の検証 (BVA)"""
    repo = ExcelRepository(temp_excel_file)
    results = repo.fetch_all()

    assert len(results) == 1
    large = results[0]
    assert large.name == "大1"
    assert len(large.medium_categories) == 1
    medium = large.medium_categories[0]
    assert medium.name == "中1"
    assert len(medium.small_categories) == 1
    small = medium.small_categories[0]
    assert small.name == "小1"
    assert small.description == "説明1"

    # ffill により A.1.1.2 も同じ階層にぶら下がるはず
    assert len(small.requirements) == 2
    assert small.requirements[0].id == "A.1.1.1"
    assert small.requirements[1].id == "A.1.1.2"
    assert small.requirements[1].requirement == "内容2"


@pytest.mark.parametrize(
    "mark, expected",
    [
        ("○", True),
        ("◎", True),
        ("x", False),
        (None, False),
        ("", False),
    ],
)
def test_is_duplicate_and_important_logic_mcdc(tmp_path, mark, expected):
    """重複・重要フラグの判定ロジック検証 (MC/DC)"""
    file_path = tmp_path / f"test_mcdc_{mark}.xlsx"
    header = [["H"] * 16] * 2
    data = [["ID", "L", "M", "S", "D", mark, mark, "REQ"] + [None] * 8]

    df = pd.DataFrame(header + data)
    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        pd.DataFrame().to_excel(writer, sheet_name="D")
        df.to_excel(writer, sheet_name="T", index=False, header=False)

    repo = ExcelRepository(str(file_path))
    res = repo.fetch_all()
    req = res[0].medium_categories[0].small_categories[0].requirements[0]

    assert req.is_duplicate == expected
    assert req.is_important == expected


def test_fetch_all_skips_invalid_rows(tmp_path):
    """無効な行 (IDまたは内容が欠損) のスキップ検証 (BVA)"""
    file_path = tmp_path / "test_skip.xlsx"
    header = [["H"] * 16] * 2
    data = [
        [None, "L", "M", "S", "D", None, None, "REQ"],  # ID欠損
        ["ID", "L", "M", "S", "D", None, None, None],  # 内容欠損
    ]
    df = pd.DataFrame(header + data)
    with pd.ExcelWriter(file_path, engine="openpyxl") as writer:
        pd.DataFrame().to_excel(writer, sheet_name="D")
        df.to_excel(writer, sheet_name="T", index=False, header=False)

    repo = ExcelRepository(str(file_path))
    assert len(repo.fetch_all()) == 0
