import tempfile
from pathlib import Path

import pytest
from hypothesis import given
from hypothesis import strategies as st

from ipa_nfrs_converter.domain.models import LargeCategory, MediumCategory, Requirement, SmallCategory
from ipa_nfrs_converter.infrastructure.md_writer import MarkdownWriter
from tests.ipa_nfrs_converter.strategies import large_category_strategy

# --- プロパティベーステスト ---


@given(st.lists(large_category_strategy, min_size=1, max_size=5))
def test_markdown_writer_no_crash_and_basic_structure(categories):
    """MarkdownWriter: どのような入力データでもクラッシュせず、基本構造を維持することを検証"""
    with tempfile.TemporaryDirectory() as tmpdir:
        output_path = Path(tmpdir) / "output.md"
        writer = MarkdownWriter(str(output_path))

        # 実行 (No Crash)
        writer.output(categories)

        # ファイルが作成されているか
        assert output_path.exists()
        content = output_path.read_text(encoding="utf-8")

        # 基本構造の検証 (不変条件)
        assert "# IPA 非機能要求グレード 抽出結果" in content

        for large in categories:
            if large.name.strip():
                expected_name = large.name.replace("\r", "").replace("\n", " ")
                assert f"## {expected_name}" in content

            for medium in large.medium_categories:
                if medium.name.strip():
                    expected_m_name = medium.name.replace("\r", "").replace("\n", " ")
                    assert f"### {expected_m_name}" in content

                for small in medium.small_categories:
                    if small.name.strip():
                        expected_s_name = small.name.replace("\r", "").replace("\n", " ")
                        assert f"#### {expected_s_name}" in content

                    for req in small.requirements:
                        if req.id.strip():
                            expected_r_id = req.id.replace("\r", "").replace("\n", "")
                            assert f"##### {expected_r_id}" in content


@given(st.text())
def test_format_tagged_text_invariants(input_text):
    """_format_tagged_text: 任意のテキスト入力に対してフォーマットが壊れないことを検証"""
    writer = MarkdownWriter("dummy.md")
    label = "TestLabel"

    formatted = writer._format_tagged_text(label, input_text)

    assert isinstance(formatted, list)
    assert len(formatted) > 0

    full_output = "\n".join(formatted)
    if input_text.strip():
        assert f"**{label}**" in full_output


# --- 詳細ロジック検証 ---


@pytest.fixture
def temp_md_file(tmp_path):
    return tmp_path / "test_output.md"


@pytest.mark.parametrize(
    "label, input_text, expected_fragments",
    [
        ("備考", "【タグ1】内容1", ["- **備考**:", "  - 【タグ1】", "    内容1"]),
        ("備考", "単なるテキスト", ["- **備考**: 単なるテキスト"]),
        ("備考", "行1\n行2", ["- **備考**: 行1", "  行2"]),
        ("備考", "【T1】C1\n【T2】C2", ["  - 【T1】", "    C1", "  - 【T2】", "    C2"]),
        ("備考", "", ["- **備考**: "]),
    ],
)
def test_md_writer_tagged_text_logic(temp_md_file, label, input_text, expected_fragments):
    writer = MarkdownWriter(str(temp_md_file))
    formatted = writer._format_tagged_text(label, input_text, inline_tag=False)

    output_str = "\n".join(formatted)
    for fragment in expected_fragments:
        assert fragment in output_str


def test_md_writer_ops_cost_formatting(temp_md_file):
    writer = MarkdownWriter(str(temp_md_file))
    input_text = "【コスト】高い"
    formatted = writer._format_tagged_text("運用コストへの影響", input_text, inline_tag=True)

    output_str = "\n".join(formatted)
    assert "  - 【コスト】高い" in output_str


def test_md_writer_full_hierarchy_with_multiline(temp_md_file):
    writer = MarkdownWriter(str(temp_md_file))

    req = Requirement(id="A.1", requirement="R", is_duplicate=False, is_important=False, levels={"L0": "V0"})
    small = SmallCategory(name="S", description="Line1\nLine2", requirements=[req])
    medium = MediumCategory(name="M", small_categories=[small])
    large = LargeCategory(name="L", medium_categories=[medium])

    writer.output([large])

    content = temp_md_file.read_text(encoding="utf-8")
    assert "> Line1" in content
    assert "> Line2" in content


# --- 基本カバレッジ ---


def test_markdown_writer_full_coverage(tmp_path):
    output_file = tmp_path / "output.md"
    writer = MarkdownWriter(str(output_file))

    req = Requirement(
        id="A.1",
        requirement="REQ",
        is_duplicate=True,
        is_important=True,
        levels={"L0": "LV0"},
        ops_cost_impact="【C】COST",
        notes="【N】NOTE",
    )
    small = SmallCategory(name="S", description="DESC", requirements=[req])
    medium = MediumCategory(name="M", small_categories=[small])
    large = LargeCategory(name="L", medium_categories=[medium])

    writer.output([large])

    content = output_file.read_text(encoding="utf-8")
    assert "## L" in content
    assert "##### A.1: REQ" in content
    assert "- **重複項目**: あり" in content
