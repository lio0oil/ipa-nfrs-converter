import os
from pathlib import Path


def check_mirroring(src_dir: str, tests_dir: str):
    src_path = Path(src_dir)
    tests_path = Path(tests_dir)

    missing_tests = []

    for py_file in src_path.glob("**/*.py"):
        if py_file.name == "__init__.py":
            continue

        rel_path = py_file.relative_to(src_path)
        test_file_name = f"test_{py_file.name}"
        test_file_path = tests_path / rel_path.parent / test_file_name

        if not test_file_path.exists():
            missing_tests.append({"source": str(py_file), "expected_test": str(test_file_path)})

    return missing_tests


if __name__ == "__main__":
    src = "src/ipa_nfrs_converter"
    tests = "tests/ipa_nfrs_converter"

    if not os.path.exists(src) or not os.path.exists(tests):
        print(f"Error: Directories {src} or {tests} do not exist.")
        exit(1)

    missing = check_mirroring(src, tests)

    if not missing:
        print("Success: All source files have corresponding test files (Mirroring OK).")
    else:
        print(f"Failure: {len(missing)} missing test files found:")
        for item in missing:
            print(f"  - Source: {item['source']}")
            print(f"    Expected: {item['expected_test']}")
