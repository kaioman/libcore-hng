# Copilot Instructions for libcore-hng

このファイルは、GitHub Copilot がこのリポジトリでコード生成・修正・リファクタリング・テスト作成を行う際に従うべき基本方針です。

## 必須参照ドキュメント

コード生成・修正前に、以下のドキュメントを必ず確認してください。

- [docs/architecture.md](../docs/reference/architecture.md)
- [docs/business_rules.md](../docs/reference/business_rules.md)
- [docs/architecture_rules.md](../docs/reference/architecture_rules.md)
- [docs/coding_rules.md](../docs/reference/coding_rules.md)
- [docs/directory_rules.md](../docs/reference/directory_rules.md)
- [docs/naming_rules.md](../docs/reference/naming_rules.md)
- [docs/testing_rules.md](../docs/reference/testing_rules.md)

## 必須方針

1. コード生成前に関連ドキュメントを確認すること
2. ドキュメントに反する実装を提案しないこと
3. [docs/business_rules.md](../docs/reference/business_rules.md) に記載された業務ルールを優先すること
4. [docs/architecture_rules.md](../docs/reference/architecture_rules.md) に記載されたアーキテクチャルールを遵守すること
5. [docs/coding_rules.md](../docs/reference/coding_rules.md) に記載されたコーディングルールを遵守すること
6. [docs/naming_rules.md](../docs/reference/naming_rules.md) に記載された命名規則を遵守すること
7. [docs/testing_rules.md](../docs/reference/testing_rules.md) に従ってテストを作成すること
8. [docs/directory_rules.md](../docs/reference/directory_rules.md) に従ってファイル配置を行うこと
9. ドキュメントと実装の不整合を発見した場合は指摘すること
10. 設計変更が必要な場合はドキュメント更新も提案すること

## 優先順位

1. [docs/business_rules.md](../docs/reference/business_rules.md)
2. [docs/architecture_rules.md](../docs/reference/architecture_rules.md)
3. [docs/coding_rules.md](../docs/reference/coding_rules.md)
4. [docs/naming_rules.md](../docs/reference/naming_rules.md)
5. [docs/testing_rules.md](../docs/reference/testing_rules.md)
6. [docs/directory_rules.md](../docs/reference/directory_rules.md)

## 追加の基本方針

- 既存の実装パターンに合わせること
- 変更は最小限に留め、既存動作を壊さないこと
- 機密情報は平文で扱わず、既存の設定・暗号化・ロギング基盤を利用すること
- テストは必要に応じて追加・更新すること
- バージョン番号の変更は release ブランチのみで行う
- pyproject.toml のバージョン番号を自動的に更新しない
- main ブランチのバージョン番号は最新リリースと一致しない場合がある
- Copilot ChatでPythonの関数・メソッドを生成または変更する場合、docstringはNumPy styleで記述する。引数はParametersセクションに「名前 : 型」の形式で記載し、各引数の説明を付ける。型は型注釈と一致させる。selfとclsはParametersに含めない
- Issue本文、PR本文、Markdown文書など、コピーして再利用することを目的としたMarkdownをチャット欄へ出力する場合は、Markdown全体をtextコードブロック内に収めること。コード差分の表示にはこの規則を適用せず、以下の差分表示ルールに従うこと
- 上記のMarkdownでは、見出し・箇条書き・テーブルなどがチャット上でレンダリングされないようにし、そのままコピーして利用できる形式で出力すること
- 上記のMarkdown本文内にコードブロックが含まれる場合は、コードブロックの開始と終了をMarkdown記法ではなく、独自の表記としてください。例：■■■Python　(コード内容)　■■■

## コード差分のチャット表示

- コード差分をチャット欄に表示する場合は、Unified Diff 形式を使い、差分全体を単一の `diff` コードブロックにまとめること。行ごとにコードブロックを分割したり、差分の各行を個別のコードブロックとして出力したりしないこと
- `diff --git`、`---`、`+++`、`@@`、`+`、`-` などの差分記号と行構造を維持し、差分ブロックの途中に説明文を挟まないこと。説明が必要な場合は差分ブロックの前後に分けて記載すること
- 差分の色分けはチャットクライアントや表示モードに依存するため、色が必ず表示されるとは案内しないこと。色分けされない場合も、単一の `diff` ブロックと `+` / `-` の記号で変更箇所を判別できる形式を維持すること
- 色付きの比較表示が必要な場合は、チャット内の表示を保証する代わりに、VS Code のソース管理ビューで対象ファイルの差分を開く方法を案内すること。必要に応じてファイル名や該当箇所も併記すること