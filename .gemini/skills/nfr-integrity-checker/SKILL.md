---
name: nfr-integrity-checker
description: 変換後の非機能要求（NFR）データの整合性を検証するスキル。出力されたJSONやMarkdownがIPAの階層構造やルールに従っているかを自動チェックします。
---

# NFR 整合性検証 (nfr-integrity-checker)

このスキルは、IPA 非機能要求グレード活用シートから変換されたデータの品質を保証するためのものです。

## 主な機能
- **JSON 構造検証**: `output/output.json` が、大・中・小項目の正しい階層構造を持ち、各要求項目に必要なフィールド（ID、要求内容、レベル定義など）が含まれているかを確認します。
- **データ欠損検知**: 空の名前や、レベル定義が空の要求項目を特定します。

## 使用方法

変換処理の後、または出力データの品質を確認したい時に、以下の検証スクリプトを実行してください。

```powershell
uv run python .gemini/skills/nfr-integrity-checker/scripts/validate_nfr.py
```

### 検証項目
- ルート要素が `LargeCategory` のリストであること
- 各 `LargeCategory` に `name` と `medium_categories` があること
- 各 `MediumCategory` に `name` と `small_categories` があること
- 各 `SmallCategory` に `name`, `description`, `requirements` があること
- 各 `Requirement` に `id`, `requirement`, `levels` があり、`levels` が空でないこと
