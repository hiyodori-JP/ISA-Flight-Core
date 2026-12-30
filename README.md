# ISA FLIGHT CORE

[English](README_en.md)

Arma Reforger で本格的な固定翼機を飛ばすための MOD。

- スクリプトの 6 自由度フライトモデルで、機体ごとの性能を設定ファイルから再現する
- 実機に沿ったコックピット(スイッチ、MFD、HUD、始動手順)と兵装・センサーを備える
- 他の機体 MOD が共通の基盤として使えるフレームワークを目指す

## ライセンス

ISA Flight Core のうち、プロジェクトが権利を持つ独立した自作部分は、[Arma Public License（APL）](https://www.bohemia.net/en/licenses/arma-public-license) で利用できます。
第三者由来の部分には元の条件が適用されます。GPL-2.0 対象の表示処理を含む現行の MOD 全体を配布する場合は、[GPL-2.0](docs/licenses/GPL-2.0.txt) が適用されます。適用範囲は [LICENSE](LICENSE) を参照してください。

## 依存MOD

ISA Vehicle Core（`6D7A1B4D9EC018E2`）をWorkbenchのアドオン検索先に登録してください。ISA Naval Core は不要です。

## 同梱機と独立機体 MOD

F-16C Block 52 は独立した **ISA F-16C** MOD で提供します。機体を使うときは、Vehicle Core と Flight Core と一緒に読み込んでください。

操作は「設定 → 操作 → ISA Flight Core」にまとまっています。機体専用の項目には機体名が付きます。右ShiftでON・展開、右Ctrlと同じキーでOFF・格納を選びます。**F4** で始動、**N** で駐機ブレーキ、移動中の **X** でエアブレーキ、**Z** でメニュー、**6** でECM、**F1** でチャフ・フレアを操作します。

画面上のMFD・RWR補助表示は初期オンです。電源OFFでもENG・SYSと駐機ブレーキの状態を確認できます。**右Ctrl＋U** で隠し、**右Shift＋U** で再表示します。

**Esc** はパイロットメニュー、甲板LSOメニュー、キーボードパネル、コックピットカーソル、地上再武装画面を手前から1つずつ閉じます。閉じるUIがなければ標準のポーズメニューが開きます。[キーボード操作](docs/Keyboard.md)

## 開発に参加する方へ

機体MODを設定と素材だけで作れる範囲を広げるため、COREでは共通処理に加え、標準の計器・表示ページ・機体系統の動作・共用素材もPRで受け付けます。最初の利用機体が1機でも提案できます。新しい機体本体は独立MODとして配布してください。[PRの判断基準と具体例](CONTRIBUTING.md)

機体設定の例は[標準計器と後席表示](docs/Cockpit_Instruments.md)と[機体ごとの外部灯](docs/Exterior_Lights.md)、[射出座席とパラシュート](docs/Ejection.md)を参照してください。
