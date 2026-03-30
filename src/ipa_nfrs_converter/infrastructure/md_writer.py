import os
import re

from ipa_nfrs_converter.domain.models import LargeCategory, NFROutputPort, Requirement


class MarkdownWriter(NFROutputPort):
    """Markdown 形式でファイルに出力する実装"""

    def __init__(self, output_path: str):
        self.output_path = output_path

    def output(self, data: list[LargeCategory]) -> None:
        lines = ["# IPA 非機能要求グレード 抽出結果\n"]
        for large in data:
            name = large.name.replace("\r", "").replace("\n", " ")
            lines.append(f"## {name}")
            for medium in large.medium_categories:
                m_name = medium.name.replace("\r", "").replace("\n", " ")
                lines.append(f"### {m_name}")
                for small in medium.small_categories:
                    s_name = small.name.replace("\r", "").replace("\n", " ")
                    lines.append(f"#### {s_name}")
                    desc = small.description.replace("\n", "\n> ")
                    lines.append(f"> {desc}\n")
                    for req in small.requirements:
                        r_id = req.id.replace("\r", "").replace("\n", "")
                        lines.append(f"##### {r_id}: {req.requirement}")
                        lines.extend(self._format_attributes(req))
                        lines.append("")

        output_dir = os.path.dirname(self.output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
        with open(self.output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

    def _format_attributes(self, req: Requirement) -> list[str]:
        attrs = []
        if req.is_duplicate:
            attrs.append("- **重複項目**: あり")
        if req.is_important:
            attrs.append("- **重要項目**: あり")

        level_lines = []
        for key in sorted(req.levels.keys()):
            level_text = req.levels[key]
            if level_text and str(level_text).strip():
                text = str(level_text).strip().replace("\n", "\n    ")
                level_lines.append(f"  - {key}: {text}")

        if level_lines:
            attrs.append("- **レベル一覧**:")
            attrs.extend(level_lines)

        if req.ops_cost_impact:
            attrs.extend(self._format_tagged_text("運用コストへの影響", req.ops_cost_impact, inline_tag=True))

        if req.notes:
            attrs.extend(self._format_tagged_text("備考", req.notes))

        return attrs

    def _format_tagged_text(self, label: str, text: str, *, inline_tag: bool = False) -> list[str]:
        text = text.strip()
        parts = re.split(r"(【[^】]+】)", text)
        attrs = []
        if len(parts) > 1:
            attrs.append(f"- **{label}**:")
            current_label = ""
            for part in parts:
                if not part.strip():
                    continue
                if part.startswith("【") and part.endswith("】"):
                    current_label = part
                else:
                    content = part.strip().replace("\n", "\n    ")
                    prefix = f"  - {current_label}" if inline_tag else f"  - {current_label}\n    "
                    attrs.append(f"{prefix}{content}")
        else:
            formatted = text.replace("\n", "\n  ")
            attrs.append(f"- **{label}**: {formatted}")
        return attrs
