import json
import subprocess
import sys


def run_command(command: list[str], name: str) -> dict:
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=True, encoding="utf-8")
        return {"name": name, "success": True, "output": result.stdout}
    except subprocess.CalledProcessError as e:
        stdout = e.stdout if e.stdout else ""
        stderr = e.stderr if e.stderr else ""
        return {"name": name, "success": False, "output": stdout + stderr}
    except Exception as e:
        return {"name": name, "success": False, "output": str(e)}


def main() -> None:
    # 1. リンターの実行
    ruff_res = run_command(["uv", "run", "ruff", "check", "."], "Ruff (Linter)")

    # 2. テストの実行
    pytest_res = run_command(["uv", "run", "pytest"], "Pytest")

    # 全体の合否
    all_success = ruff_res["success"] and pytest_res["success"]

    # JSON 形式で出力 (AfterTool フックが Gemini CLI に渡す形式)
    output = {
        "hookSpecificOutput": {
            "additionalContext": (
                f"### Quality Check Result\n"
                f"- Ruff: {'Success' if ruff_res['success'] else 'Failed'}\n"
                f"- Pytest: {'Success' if pytest_res['success'] else 'Failed'}\n\n"
                + (f"Errors:\n{ruff_res['output']}\n{pytest_res['output']}" if not all_success else "All quality checks passed.")
            )
        },
        "systemMessage": "Quality check (Ruff & Pytest) completed.",
    }

    print(json.dumps(output))
    if not all_success:
        sys.exit(1)


if __name__ == "__main__":
    main()
