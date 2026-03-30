# IPA NFRs Converter

IPA（独立行政法人情報処理推進機構）が提供している「非機能要求グレード」の活用シート（Excel）を、解析や再利用が容易な Markdown および JSON 形式に変換するためのツールです。

**本プロジェクトのコード、ドキュメント、および構成はすべて AI（Gemini）によって生成されました。**

## 概要

このツールは、複雑な結合セルを含む IPA の Excel シート（`.xls` 形式）を読み込み、論理的な階層構造（大項目 > 中項目 > 小項目 > 要求項目）を維持したまま抽出します。

- **Markdown 出力**: 人間が読みやすく、ドキュメントとしてそのまま利用可能。
- **JSON 出力**: プログラムによる解析や、他のツールへのインポートに最適。

## 動作環境

- Python 3.12 以上
- [uv](https://github.com/astral-sh/uv) (推奨)

## 使い方

1. **準備**: IPA の `06_活用シート.xls` を準備します。
2. **インストール**:
   ```powershell
   uv sync
   ```
3. **実行**:
   ```powershell
   # デフォルト（カレントディレクトリの 06_活用シート.xls を変換）
   uv run ipa-nfrs-converter

   # 入力ファイルを指定して実行
   uv run ipa-nfrs-converter path/to/your_file.xls
   ```
4. **結果**: `output/` ディレクトリに `output.md` と `output.json` が生成されます。

## 開発者向け

品質維持とセキュリティ確保のために、以下のセットアップを行ってください。

1. **依存関係のインストール**:
   ```powershell
   uv sync
   ```

2. **Git フック (pre-commit) の有効化**:
   コミット時に機密情報の混入やコード品質を自動チェックするために、以下のコマンドを実行します。
   ```powershell
   uv run pre-commit install
   ```

3. **一括チェック (Lint & Test)**:
   手動でチェックを行う場合は、以下のコマンドを利用できます。
   ```powershell
   uv run scripts/check.py
   ```

### Gemini スキルのインストール

このプロジェクトには、Gemini CLI（AI エージェント）の機能を拡張するカスタムスキルが含まれています。インストールすることで、AI がより正確にデータの整合性を検証したり、ドキュメントを同期させたりできるようになります。

```powershell
# スキルのインストール（初回のみ）
gemini skills install .gemini/skills/design-principle-reviewer --scope workspace
gemini skills install .gemini/skills/nfr-integrity-checker --scope workspace
gemini skills install .gemini/skills/nfr-doc-syncer --scope workspace
gemini skills install .gemini/skills/test-sufficiency-reviewer --scope workspace

# インストールしたスキルを有効化（セッションごと）
# ※ Gemini CLI の対話モードで実行してください
/skills reload
```

## ライセンス

[MIT License](LICENSE)

Copyright (c) 2026 lio0oil
