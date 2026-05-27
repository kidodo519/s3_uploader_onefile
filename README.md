・提供元：インクレイズテクノロジー株式会社
・用途：CSVファイルを指定S3バケットへアップロードするためのツール
・実行ファイル名：s3_uploader.exe
・設定ファイル：config.yaml
・通信先：AWS S3 / HTTPS 443
実行後の動作はconfig.yamlの `csv.delete_after_upload` で切り替えできます。`false` の場合はアップロード済みCSVファイルをcsvフォルダからprocessed-csvフォルダへ移動し、`true` の場合は移動せず削除します。