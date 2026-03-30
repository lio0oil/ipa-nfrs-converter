import re
from pathlib import Path


def extract_models(models_path: Path):
    if not models_path.exists():
        return "Error: models.py not found."

    content = models_path.read_text(encoding="utf-8")

    # Better regex to find Pydantic classes and their fields
    classes = re.findall(r'class (\w+)\(BaseModel\):\n\s+"""(.*?)"""(.*?)(?=\nclass|\Z)', content, re.DOTALL)

    markdown_list = []
    for class_name, docstring, fields_block in classes:
        markdown_list.append(f"### {class_name}")
        markdown_list.append(f"{docstring.strip()}\n")

        markdown_list.append("| フィールド | 型 | 説明 |")
        markdown_list.append("| :--- | :--- | :--- |")

        # Field regex: only match until end of line or '='
        fields = re.findall(r"^\s+(\w+):\s+([^=\n]+)(?:\s+=\s+.*)?$", fields_block, re.MULTILINE)
        for field_name, field_type in fields:
            markdown_list.append(f"| {field_name} | `{field_type.strip()}` | |")

        markdown_list.append("")

    return "\n".join(markdown_list)


def update_spec(spec_path: Path, models_markdown: str):
    if not spec_path.exists():
        print(f"Error: {spec_path} not found.")
        return

    content = spec_path.read_text(encoding="utf-8")

    start_tag = "<!-- DOMAIN_MODELS_START -->"
    end_tag = "<!-- DOMAIN_MODELS_END -->"

    pattern = re.escape(start_tag) + r".*?" + re.escape(end_tag)
    replacement = f"{start_tag}\n{models_markdown}\n{end_tag}"

    new_content = re.sub(pattern, replacement, content, flags=re.DOTALL)

    spec_path.write_text(new_content, encoding="utf-8")
    print(f"Success: Updated {spec_path} with latest domain models.")


def main():
    models_path = Path("src/ipa_nfrs_converter/domain/models.py")
    spec_path = Path("SPEC.md")

    models_markdown = extract_models(models_path)
    update_spec(spec_path, models_markdown)


if __name__ == "__main__":
    main()
