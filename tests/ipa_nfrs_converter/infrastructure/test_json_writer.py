import json

from ipa_nfrs_converter.domain.models import (
    LargeCategory,
    MediumCategory,
    Requirement,
    SmallCategory,
)
from ipa_nfrs_converter.infrastructure.json_writer import JsonWriter


def test_json_writer_coverage(tmp_path):
    output_file = tmp_path / "output.json"
    writer = JsonWriter(str(output_file))

    req = Requirement(id="J.1", requirement="R", is_duplicate=False, is_important=True, levels={"L0": "L0"})
    small = SmallCategory(name="S", description="D", requirements=[req])
    medium = MediumCategory(name="M", small_categories=[small])
    large = LargeCategory(name="L", medium_categories=[medium])

    writer.output([large])

    js_data = json.loads(output_file.read_text(encoding="utf-8"))
    assert js_data[0]["name"] == "L"
