import json
import sys
from pathlib import Path


def _check_requirement(req, path_info, errors):
    req_id = req.get("id", "Unknown")
    if "id" not in req:
        errors.append(f"Requirement at {path_info} is missing 'id'.")
    if "requirement" not in req:
        errors.append(f"Requirement {req_id} is missing 'requirement'.")
    if "levels" not in req or not req["levels"]:
        errors.append(f"Requirement {req_id} has no levels defined.")


def _check_small(small, path_info, errors):
    small_name = small.get("name", "Unknown")
    if "name" not in small:
        errors.append(f"{path_info} is missing 'name'.")
    if "requirements" not in small:
        errors.append(f"{path_info} ({small_name}) is missing 'requirements'.")
    else:
        for m, req in enumerate(small["requirements"]):
            _check_requirement(req, f"{path_info}.{m}", errors)


def _check_medium(medium, path_info, errors):
    medium_name = medium.get("name", "Unknown")
    if "name" not in medium:
        errors.append(f"{path_info} is missing 'name'.")
    if "small_categories" not in medium:
        errors.append(f"{path_info} ({medium_name}) is missing 'small_categories'.")
    else:
        for k, small in enumerate(medium["small_categories"]):
            _check_small(small, f"{path_info}.SmallCategory[{k}]", errors)


def _check_large(large, i, errors):
    large_name = large.get("name", "Unknown")
    if "name" not in large:
        errors.append(f"LargeCategory[{i}] is missing 'name'.")
    if "medium_categories" not in large:
        errors.append(f"LargeCategory[{i}] ({large_name}) is missing 'medium_categories'.")
    else:
        for j, medium in enumerate(large["medium_categories"]):
            _check_medium(medium, f"LargeCategory[{i}].MediumCategory[{j}]", errors)


def validate_json(file_path: Path):
    if not file_path.exists():
        print(f"Error: {file_path} not found.")
        return False

    try:
        with open(file_path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"Error: Failed to parse JSON: {e}")
        return False

    errors = []
    if not isinstance(data, list):
        errors.append("Root must be a list of LargeCategory.")
    else:
        for i, large in enumerate(data):
            _check_large(large, i, errors)

    if errors:
        print(f"Found {len(errors)} errors:")
        for err in errors[:20]:  # Show first 20 errors
            print(f" - {err}")
        if len(errors) > 20:
            print(f" ... and {len(errors) - 20} more errors.")
        return False

    print("Success: JSON Integrity Check Passed (All categories and requirements have required fields and levels).")
    return True


def main():
    json_path = Path("output/output.json")
    success = validate_json(json_path)
    if not success:
        sys.exit(1)


if __name__ == "__main__":
    main()
