---
name: nfr-doc-syncer
description: Pydantic モデルとドキュメント（SPEC.md等）の整合性を保つスキル。コードの変更を自動的にドキュメントに反映させます。
---

# ドキュメント同期 (nfr-doc-syncer)

このスキルは、`src/ipa_nfrs_converter/domain/models.py` で定義されたドメインモデル（Pydantic クラス）の情報を、`SPEC.md` などの仕様書に自動で同期させるためのものです。

## 主な機能
- **モデル抽出**: `models.py` からクラス名、ドキュメント文字列、フィールド名、型情報を抽出します。
- **SPEC.md 更新**: `SPEC.md` 内の特定のプレースホルダー（`<!-- DOMAIN_MODELS_START -->` 等）の間のコンテンツを最新のモデル情報で上書きします。

## 使用方法

ドメインモデルを修正した後、またはドキュメントを最新の状態に更新したい時に、以下の同期スクリプトを実行してください。

```powershell
uv run python .gemini/skills/nfr-doc-syncer/scripts/sync_docs.py
```

### 対象ファイル
- 入力: `src/ipa_nfrs_converter/domain/models.py`
- 出力: `SPEC.md`
