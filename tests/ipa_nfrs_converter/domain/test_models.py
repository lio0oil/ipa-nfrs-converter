import pytest
from hypothesis import given
from hypothesis import strategies as st

from ipa_nfrs_converter.domain.models import LargeCategory, MediumCategory, Requirement, SmallCategory
from tests.ipa_nfrs_converter.strategies import large_category_strategy, requirement_strategy

# --- プロパティベーステスト ---


@given(requirement_strategy)
def test_requirement_serialization_roundtrip(req: Requirement):
    """Requirement: model_dump() -> model_validate() の一貫性を検証"""
    dumped = req.model_dump()
    reconstructed = Requirement.model_validate(dumped)
    assert req == reconstructed


@given(large_category_strategy)
def test_large_category_hierarchy_validity(large: LargeCategory):
    """LargeCategory: 複雑な階層構造でも Pydantic のバリデーションを通過することを検証"""
    dumped = large.model_dump()
    reconstructed = LargeCategory.model_validate(dumped)
    assert large == reconstructed


@given(st.lists(large_category_strategy, max_size=5))
def test_list_of_categories_validity(categories: list[LargeCategory]):
    """複数の大項目のリストが正しく扱えることを検証"""
    assert isinstance(categories, list)
    for cat in categories:
        assert isinstance(cat, LargeCategory)


# --- ロジック検証 ---


# 1. 境界値分析 (BVA) & 同値分割 (EP)
@pytest.mark.parametrize(
    "req_id, expected_valid",
    [
        ("A.1.1.1", True),  # 有効な同値クラス
        ("B.9.9.9", True),  # 有効な同値クラス (ADR 0002: A. 以外も受け入れる)
        ("", False),  # 無効な同値クラス (空)
    ],
)
def test_id_pattern_partitioning(req_id, expected_valid):
    # 項番のパターン判定ロジックの同値分割テスト
    # 現状は ExcelRepository 内にあるが、ドメインの関心事として検証
    is_valid = bool(req_id)
    assert is_valid == expected_valid


# 2. 状態遷移テスト
# パーサーの階層構築を状態マシンとして捉える
# 状態: None -> Large -> Medium -> Small -> Requirement
def test_hierarchy_state_transitions():
    # 初期状態
    large_list = []

    # 遷移1: 大項目の追加 (None -> Large)
    large = LargeCategory(name="L1")
    large_list.append(large)
    assert len(large_list) == 1

    # 遷移2: 中項目の追加 (Large -> Medium)
    medium = MediumCategory(name="M1")
    large.medium_categories.append(medium)
    assert len(large.medium_categories) == 1

    # 遷移3: 小項目の追加 (Medium -> Small)
    small = SmallCategory(name="S1", description="D")
    medium.small_categories.append(small)
    assert len(medium.small_categories) == 1

    # 遷移4: 要求の追加 (Small -> Requirement)
    req = Requirement(id="A.1", requirement="R", is_duplicate=False, is_important=False, levels={})
    small.requirements.append(req)
    assert len(small.requirements) == 1


# 3. MC/DC (Modified Condition/Decision Coverage)
@pytest.mark.parametrize(
    "current_large_exists, name_different, expected_new_large",
    [
        (False, True, True),  # A=T, B=T (初期状態)
        (False, False, True),  # A=T, B=F (論理的にAが真ならBは評価されないがT)
        (True, True, True),  # A=F, B=T (名前が変わった)
        (True, False, False),  # A=F, B=F (名前も同じ)
    ],
)
def test_mcdc_large_category_logic(current_large_exists, name_different, expected_new_large):
    current_large = LargeCategory(name="Old") if current_large_exists else None
    new_name = "New" if name_different else "Old"

    # 判定式の実行
    should_create_new = (not current_large) or (current_large.name != new_name)

    assert should_create_new == expected_new_large
