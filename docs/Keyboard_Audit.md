# Flight Core 入力割り当て監査

対象は F-14B・F-15E・F-16C が共用する Flight Core の初期入力です。旧キー欄は最初の入力見直し前、新キー欄は今回の生成結果です。「—」は初期キーなしです。記号は英語配列名、数字は上段です。

## 照合範囲と結果

`python -B compare_actions.py --game-addons "<Reforgerのインストール先>/addons"` を Steam ビルド 26639613 のローカルインストールに対して実行しました。標準データ、同梱コンテンツとWorkshopの251個のPAKを走査し、ワークスペースの ISA MOD と合わせて43件の入力定義を読み取りました。導入済みFlight Coreは作業版と同じGUIDのため、比較には作業版の定義を使いました。

| 照合項目 | 結果 |
| --- | --- |
| Flight Core・3機種の設定ファイル中の右Alt（`KC_RMENU`） | 0件 |
| 同一コンテキスト内・同時に有効になるコンテキスト間の重複 | 0件 |
| 標準および他MODとの併用時に有効な既定割り当ての衝突 | 0件 |

- 搭乗中は標準のグローバル、ゲーム内、視点、車両共通、インタラクト、VON、通知・投票を照合しました。Gは標準VONメニューとヒント、TとCaps LockはVON、スラッシュはチャット、Backspaceは視点切替、Jは課題、Hはヒント、F9／F10は通知・投票・Workbench側に確保しています。
- 無線メニュー、チャット、インベントリ、ダイアログ、GMを表示中は操縦入力と後席入力を休止します。補給画面は独立した入力コンテキストです。地上、車両運転席、標準ヘリ、砲塔、地図・インベントリ画面、Workbenchデバッグ、ギャラリーは各コンテキストを確認し、Flight Coreの操縦と同時に有効なものを比較対象にしました。地上SOFLAMは歩兵のコンテキストで照合しています。
- ワークスペースでは ISA Radio System、ISA Sound System、ISA Naval Core の入力定義を読み取りました。無線のFとテンキー、聴覚保護のF2／F3とパッド下を確認しました。海軍の操舵・射撃キーは海軍の操舵席・射撃画面で有効です。ISA VON System Archive は保存用、ISA Loading Gallery はロード画面用です。
- 導入済みMODでは CIE Thermal のグローバル入力、ACM Flight CORE の搭乗者入力、WCS Armaments の航空機入力、ACMS の操作などを照合しました。専用ヘリ、他MODの操縦席、砲塔・照準器は個別のコンテキストです。Flight Coreは独自の操縦を使い、標準航空機用のキーボード割り当ても保守的に予約しています。
- 同じ単キーを修飾キー付きで使う場合は修飾キーを先に押します。Reforger の InputSourceCombo は最初の入力で後続キーの単独操作を抑えます。ゲーム内での機器操作とサーバーごとのMOD構成・個別に変更された割り当ては未確認です。[Bohemia Input Manager](https://community.bistudio.com/wiki/Arma_Reforger%3AInput_Manager)

### 左AltとVの扱い

- 標準 `PlayerCameraContext` の `Freelook` は左Alt（`KC_LMENU`）を単独の保持入力として読み、同じキーにリセットと切替もあります。左Altを先に押す組み合わせでは後続キーが抑制の対象になるため、左Altのフリールック入力まで抑えられる根拠はありません。既定の組み合わせには左Ctrlを採用しました。判定は標準定義とコンボ仕様に基づき、ゲーム内の実機操作は未確認です。[Bohemia Input Manager](https://community.bistudio.com/wiki/Arma_Reforger%3AInput_Manager)
- Vの所属は `ISA_FC_PilotWeaponContext` のみです。ローカル操縦者で、前席を操作でき、標準の歩兵武器操作や標準車両の兵装選択が有効になっていないときに有効化します。歩兵の射撃モード・銃口切替・バイポッドと、WCS Armaments の `AirplaneContext` から参照される兵装切替を照合しました。
- 検証器はCRLFのMOD設定も読み取り、左Altの先頭キーの重なりとVに対するネイティブ操作の優先を検査します。機体と艦上運用の167アクション・15コンテキストを対象とします。左Ctrl＋F9は未割り当てです。

### 今回の変更（直前の設定 → 現在）

| 操作 | 旧 → 新 |
| --- | --- |
| 兵装選択／SOI | K → V／F6 → 左Ctrl＋V |
| 空対空・空対地・ドッグファイト・ミサイル優先／投下サブモード | 9・0・－・＝ → 左Ctrl＋1〜4／右Ctrl＋セミコロン → 左Ctrl＋5 |
| 目標指定・解除／レーダー距離 | 左Ctrl＋F・Zを追加／左Ctrl＋Q・Eを追加 |
| 双発機のレーダー画面／MFD・RWR補助表示 | F8 → 左Ctrl＋R／F7 → 左Ctrl＋Tab |
| 駐機ブレーキ | 右Ctrl＋B → 左Ctrl＋B |

## 全アクションの旧・新設定

機体側160件の旧キーと現在の割り当てです。艦上運用の7件は [Carrier Opsへの受け渡し](../../_handoff_CarrierOps_F14B/MANIFEST.md) に掲載しています。マウス・パッド欄には現在の物理入力を示します。HOTASは設定画面の空欄に割り当てられます。

| アクション | 旧キー | 旧修飾 | 新キー | 新修飾 | マウス・パッド等（現在） | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ISA_FC_PitchUp` | S | — | S | — | — | 共通 | 機首上げ |
| `ISA_FC_PitchDown` | W | — | W | — | — | 共通 | 機首下げ |
| `ISA_FC_RollLeft` | A | — | A | — | — | 共通 | 左ロール |
| `ISA_FC_RollRight` | D | — | D | — | — | 共通 | 右ロール |
| `ISA_FC_YawLeft` | Q | — | Q | — | `gamepad0:thumb_left` + `gamepad0:right_thumb_horizontal-` | 共通 | 左ラダー |
| `ISA_FC_YawRight` | E | — | E | — | `gamepad0:thumb_left` + `gamepad0:right_thumb_horizontal+` | 共通 | 右ラダー |
| `ISA_FC_ThrottleUp` | 左Shift | — | 2 | — | `gamepad0:thumb_left` + `gamepad0:right_trigger` | 共通 | スロットル増 |
| `ISA_FC_ThrottleDown` | 左Ctrl | — | 1 | — | `gamepad0:thumb_left` + `gamepad0:left_trigger` | 共通 | スロットル減 |
| `ISA_FC_PitchAxis` | — | — | — | — | `gamepad0:left_thumb_vertical-`／`gamepad0:left_thumb_vertical+` | 共通 | ピッチ軸 (スティック) |
| `ISA_FC_RollAxis` | — | — | — | — | `gamepad0:left_thumb_horizontal-`／`gamepad0:left_thumb_horizontal+` | 共通 | ロール軸 (スティック) |
| `ISA_FC_Brake` | B | — | B | — | — | 共通 | 車輪ブレーキ |
| `ISA_FC_SweepMode` | Backspace | 右Ctrl | Backspace | 右Ctrl | — | F-14B | 主翼後退角 AUTO / MAN（F-14B） |
| `ISA_FC_SweepForward` | ↑ | 右Ctrl | ↑ | 右Ctrl | — | F-14B | 主翼を前進（F-14B・手動） |
| `ISA_FC_SweepAft` | ↓ | 右Ctrl | ↓ | 右Ctrl | — | F-14B | 主翼を後退（F-14B・手動） |
| `ISA_FC_ApAttitude` | 1 | 右Ctrl | A | 右Ctrl | — | F-14B・F-15E | 自動操縦・姿勢保持 |
| `ISA_FC_ApAltitude` | 2 | 右Ctrl | S | 右Ctrl | — | F-14B・F-15E | 自動操縦・高度保持 |
| `ISA_FC_ApHeading` | 4 | 右Ctrl | D | 右Ctrl | — | F-15E | ロール・方位保持（F-15E） |
| `ISA_FC_ApBank` | 5 | 右Ctrl | Q | 右Ctrl | — | F-15E | ロール・姿勢保持（F-15E） |
| `ISA_FC_ApNavigation` | 6 | 右Ctrl | E | 右Ctrl | — | F-15E | ロール・航法追従（F-15E） |
| `ISA_FC_PitchTrimUp` | ↓ | 右Shift | ↓ | 右Shift | — | F-15E | ピッチトリム・機首上げ（F-15E） |
| `ISA_FC_PitchTrimDown` | ↑ | 右Shift | ↑ | 右Shift | — | F-15E | ピッチトリム・機首下げ（F-15E） |
| `ISA_FC_RollTrimDown` | ← | 右Shift | ← | 右Shift | — | F-15E | ロールトリム・左（F-15E） |
| `ISA_FC_RollTrimUp` | → | 右Shift | → | 右Shift | — | F-15E | ロールトリム・右（F-15E） |
| `ISA_FC_YawTrimDown` | `,` | 右Shift | `[` | 右Shift | — | F-15E | ラダートリム・左（F-15E） |
| `ISA_FC_YawTrimUp` | `.` | 右Shift | `]` | 右Shift | — | F-15E | ラダートリム・右（F-15E） |
| `ISA_FC_LandingLightDown` | 1 | 右Shift | 1 | 右Ctrl | — | 共通 | 地上走行灯・着陸灯を一段戻す |
| `ISA_FC_LandingLightUp` | 2 | 右Shift | 1 | 右Shift | — | 共通 | 地上走行灯・着陸灯を一段進める |
| `ISA_FC_Beacon` | 5 | 右Shift | 5 | 右Shift | — | 共通 | 衝突防止灯 |
| `ISA_FC_PositionLightDown` | 3 | 右Shift | 3 | 右Ctrl | — | 共通 | 航法灯を一段戻す |
| `ISA_FC_PositionLightUp` | 4 | 右Shift | 3 | 右Shift | — | 共通 | 航法灯を一段進める |
| `ISA_FC_MainPowerOn` | 5 | 右Alt | F2 | 右Shift | — | F-14B・F-15E | 主電源 ON（双発機・前席） |
| `ISA_FC_MainPowerBattery` | — | — | F6 | 右Ctrl | — | F-14B・F-15E 前席 | バッテリーのみ |
| `ISA_FC_MainPowerOff` | 6 | 右Alt | F2 | 右Ctrl | — | F-14B・F-15E | 主電源 OFF（双発機・前席） |
| `ISA_FC_DisplayPower` | 7 | 右Alt | F5 | 右Shift | — | F-14B・F-15E 前後席 | 表示器の電源（双発機） |
| `ISA_FC_DisplayDim` | 8 | — | F4 | 右Ctrl | — | F-14B・F-15E 前後席 | 表示器を暗くする（双発機） |
| `ISA_FC_DisplayBright` | 9 | — | F4 | 右Shift | — | F-14B・F-15E 前後席 | 表示器を明るくする（双発機） |
| `ISA_FC_AirScope` | R | — | R | 左Ctrl | — | F-14B・F-15E 前後席 | レーダー画面切替 |
| `ISA_FC_ScopeDown` | F8 | — | 7／Q | —／左Ctrl | — | レーダー対応機・対応する席 | レーダー表示距離を縮小 |
| `ISA_FC_ScopeUp` | F9 | — | 8／E | —／左Ctrl | — | レーダー対応機・対応する席 | レーダー表示距離を拡大 |
| `ISA_FC_Engine` | I／Home | 右Alt | F4 | — | — | 共通 | エンジン始動・停止（双発機は順次） |
| `ISA_FC_Gear` | G／PageUp | — | 3 | — | — | 共通 | 降着装置（脚） |
| `ISA_FC_Flaps` | F／PageDown | — | 4 | — | — | 共通 | フラップ |
| `ISA_FC_Leave` | X | 右Alt | X | 右Ctrl | `gamepad0:thumb_left` + `gamepad0:menu` | 共通 | 停車後に1秒保持して降機 |
| `ISA_FC_Airbrake` | X | — | 5 | — | — | 共通 | エアブレーキ |
| `ISA_FC_ParkingBrake` | N | — | B | 左Ctrl | — | 共通 | パーキングブレーキ |
| `ISA_FC_Hud` | Insert | — | Tab | 左Ctrl | — | 共通 | MFD / RWR 補助表示の切替 |
| `ISA_FC_HudOpacity` | Insert | 右Shift | F6 | 右Shift | — | 共通 | MFD / RWR 補助表示の背景不透明度 |
| `ISA_FC_Cursor` | J | 右Alt | K | 右Shift | `mouse:button2` | 共通 | 操縦席カーソルの切替 |
| `ISA_FC_LookRight` | — | — | — | — | `mouse:x_rel+` | 共通 | 視点 右 |
| `ISA_FC_LookLeft` | — | — | — | — | `mouse:x_rel-` | 共通 | 視点 左 |
| `ISA_FC_LookUp` | — | — | — | — | `mouse:y_rel-` | 共通 | 視点 上 |
| `ISA_FC_LookDown` | — | — | — | — | `mouse:y_rel+` | 共通 | 視点 下 |
| `ISA_FC_Click` | — | — | — | — | `mouse:button0`／`gamepad0:a` | 共通 | スイッチ操作。操縦席のマウス左は照準中に引き金を兼ねる |
| `ISA_FC_Hold` | — | — | — | — | — | 共通 | コックピット スイッチ長押し（追加入力） |
| `ISA_FC_Wheel` | — | — | — | — | 右Ctrl + `mouse:wheel`／L + `mouse:wheel` | 共通 | ノブ回転／Lを押したときの視点ズーム |
| `ISA_FC_Trigger` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:thumb_right` | 兵装対応機 | 引き金の追加バインド |
| `ISA_FC_Release` | Space | — | F5 | — | `gamepad0:thumb_left` + `gamepad0:x` | 兵装対応機 | 投下 (WPN REL) |
| `ISA_FC_MasterAA` | 1 | — | 1 | 左Ctrl | — | 兵装対応機 | A-A |
| `ISA_FC_MasterAG` | 2 | — | 2 | 左Ctrl | — | 兵装対応機 | A-G |
| `ISA_FC_Dogfight` | 3 | — | 3 | 左Ctrl | — | 兵装対応機 | DOGFIGHT |
| `ISA_FC_MissileOverride` | 4 | — | 4 | 左Ctrl | — | 兵装対応機 | MSL OVRD |
| `ISA_FC_MasterArm` | 0 | 右Ctrl | 0 | 右Ctrl | — | 兵装対応機 | MASTER ARM |
| `ISA_FC_IdleCutoff` | I | 右Ctrl | I | 右Ctrl | — | F-16C | アイドル / カットオフ |
| `ISA_FC_EcmToggle` | Z | — | 6 | — | — | 共通 | ECM 送信許可 / 待機 |
| `ISA_FC_CmsAft` | — | — | — | — | — | F-16C | CMS 後（F-16C・ECM / CMDS 同意） |
| `ISA_FC_CmsRight` | — | — | — | — | — | F-16C | CMS 右（F-16C・ECM 待機 / 自動散布同意解除） |
| `ISA_FC_Decoys` | C | — | F1 | — | — | 兵装対応機 | チャフ・フレア |
| `ISA_FC_WeaponStep` | V | — | V | — | `mouse:button3` | 兵装対応機・操縦席 | 兵装切り替え |
| `ISA_FC_SubMode` | `;` | — | 5 | 左Ctrl | — | 兵装対応機 | 投下モード |
| `ISA_FC_CursorUp` | ↑ | — | ↑ | — | — | センサー対応機・対応する席 | カーソル 上 / F-15E 後席第4画面切替 |
| `ISA_FC_CursorDown` | ↓ | — | ↓ | — | — | センサー対応機・対応する席 | カーソル 下 / F-15E 中央画面切替 |
| `ISA_FC_CursorLeft` | ← | — | ← | — | — | センサー対応機・対応する席 | カーソル 左 / F-15E 左画面切替 |
| `ISA_FC_CursorRight` | → | — | → | — | — | センサー対応機・対応する席 | カーソル 右 / F-15E 右画面切替 |
| `ISA_FC_Designate` | U | — | I／F | —／左Ctrl | `mouse:button4`／`gamepad0:thumb_left` + `gamepad0:shoulder_right` | センサー対応機・対応する席 | TMS 上 (指定) |
| `ISA_FC_Reject` | O | — | O／Z | —／左Ctrl | `gamepad0:thumb_left` + `gamepad0:shoulder_left` | センサー対応機・対応する席 | TMS 下 (解除) |
| `ISA_FC_TargetStep` | `-` | — | `'` | — | `gamepad0:thumb_left` + `gamepad0:right_thumb_vertical-` | センサー対応機・対応する席 | TMS 右 |
| `ISA_FC_RadarMode` | `=` | — | R | — | — | センサー対応機・対応する席 | レーダーモード |
| `ISA_FC_Azimuth` | `,` | — | `[` | 右Ctrl | — | センサー対応機・対応する席 | レーダー走査幅 |
| `ISA_FC_Bars` | `.` | — | `]` | 右Ctrl | — | センサー対応機・対応する席 | レーダーバー数 |
| `ISA_FC_AntennaUp` | `]` | — | `]` | — | — | センサー対応機・対応する席 | ANT ELEV 上 / ズーム |
| `ISA_FC_AntennaDown` | `[` | — | `[` | — | — | センサー対応機・対応する席 | ANT ELEV 下 / ズーム |
| `ISA_FC_Rearm` | Delete | — | Delete | — | — | 共通 | 補給画面 |
| `ISA_FC_UiPick` | — | — | — | — | `mouse:button0`／`gamepad0:a` | 共通 | 補給画面 選択 |
| `ISA_FC_Lase` | End | — | End | 右Ctrl | — | 航空機・SOFLAM | レーザー照射 |
| `ISA_FC_SoflamZoom` | — | — | — | — | 右Ctrl + `mouse:wheel` | 地上 SOFLAM | SOFLAM ズーム |
| `ISA_FC_Soflam` | V | — | F4 | — | `gamepad0:thumb_left` + `gamepad0:right_trigger` | 地上 SOFLAM | レーザー照射 |
| `ISA_FC_Soi` | V | 右Shift | V | 左Ctrl | `gamepad0:thumb_left` + `gamepad0:right_thumb_vertical+` | センサー対応機 | レーダー／TGPの操作先を切り替え |
| `ISA_FC_Snowplow` | `'` | — | J | 右Ctrl | — | ポッド対応機 | SNOWPLOW |
| `ISA_FC_HeadMove` | 左Alt | — | L | — | — | 共通 | 視点移動 / ズーム（長押し） |
| `ISA_FC_SwitchSeat` | F5 | — | O | 右Ctrl | — | F-14B・F-15E 前後席 | 1人搭乗時の前席・後席切替（F-14B / F-15E） |
| `ISA_FC_HeadReset` | J | — | M | — | — | 共通 | 視点リセット |
| `ISA_FC_Canopy` | K | — | F11 | 右Shift | — | 共通 | キャノピー |
| `ISA_FC_Probe` | — | — | — | — | — | 給油プローブ対応機 | 給油プローブ |
| `ISA_FC_PodStandby` | `/` | — | K | 右Ctrl | — | ポッド対応機 | TGP STANDBY |
| `ISA_FC_PadMod` | — | — | — | — | `gamepad0:thumb_left` | 共通 | ゲームパッドの追加操作（長押し） |
| `ISA_FC_PadUp` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:pad_up` | 共通 | 十字 上 |
| `ISA_FC_PadDown` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:pad_down` | 共通 | 十字 下 |
| `ISA_FC_PadLeft` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:pad_left` | 共通 | 十字 左 |
| `ISA_FC_PadRight` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:pad_right` | 共通 | 十字 右 |
| `ISA_FC_PadA` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:a` | 兵装対応機 | チャフ・フレア |
| `ISA_FC_PadB` | — | — | — | — | `gamepad0:thumb_left` + `gamepad0:b` | 兵装対応機 | 兵装選択 |
| `ISA_FC_PadL3` | — | — | — | — | `gamepad0:y` | 共通 | エアブレーキ／L3保持中は補給画面 |
| `ISA_FC_YawAxis` | — | — | — | — | — | 共通 | ラダー軸 (ペダル / ひねり) |
| `ISA_FC_ThrottleAxis` | — | — | — | — | — | 共通 | スロットル軸 |
| `ISA_FC_BrakeAxis` | — | — | — | — | — | 共通 | 車輪ブレーキ軸 (トーブレーキ) |
| `ISA_FC_BrakeLeft` | — | — | — | — | — | 共通 | 左車輪ブレーキ |
| `ISA_FC_BrakeLeftAxis` | — | — | — | — | — | 共通 | 左車輪ブレーキ軸 |
| `ISA_FC_BrakeRight` | — | — | — | — | — | 共通 | 右車輪ブレーキ |
| `ISA_FC_BrakeRightAxis` | — | — | — | — | — | 共通 | 右車輪ブレーキ軸 |
| `ISA_FC_CursorAxisX` | — | — | — | — | — | センサー対応機・対応する席 | カーソル軸 左右 |
| `ISA_FC_CursorAxisY` | — | — | — | — | — | センサー対応機・対応する席 | カーソル軸 上下 |
| `ISA_FC_EngineLeft` | — | — | — | — | — | F-14B・F-15E | 左エンジン始動・停止（双発機） |
| `ISA_FC_GeneratorLeft` | — | — | — | — | — | F-14B・F-15E | 左発電機（双発機） |
| `ISA_FC_FuelFeedLeft` | — | — | — | — | — | F-15E | 左燃料供給（F-15E） |
| `ISA_FC_GeneratorRight` | — | — | — | — | — | F-14B・F-15E | 右発電機（双発機） |
| `ISA_FC_FuelFeedRight` | — | — | — | — | — | F-15E | 右燃料供給（F-15E） |
| `ISA_FC_EngineRight` | — | — | — | — | — | F-14B・F-15E | 右エンジン始動・停止（双発機） |
| `ISA_FC_ThrottleLeftUp` | — | — | — | — | — | F-14B・F-15E | 左スロットル増（双発機） |
| `ISA_FC_ThrottleLeftDown` | — | — | — | — | — | F-14B・F-15E | 左スロットル減（双発機） |
| `ISA_FC_ThrottleLeftAxis` | — | — | — | — | — | F-14B・F-15E | 左スロットル軸（双発機） |
| `ISA_FC_ThrottleRightUp` | — | — | — | — | — | F-14B・F-15E | 右スロットル増（双発機） |
| `ISA_FC_ThrottleRightDown` | — | — | — | — | — | F-14B・F-15E | 右スロットル減（双発機） |
| `ISA_FC_ThrottleRightAxis` | — | — | — | — | — | F-14B・F-15E | 右スロットル軸（双発機） |
| `ISA_FC_LimitLeftUp` | — | — | — | — | — | F-15E | 左スロットル上限 ＋ |
| `ISA_FC_LimitLeftDown` | — | — | — | — | — | F-15E | 左スロットル上限 － |
| `ISA_FC_LimitRightUp` | — | — | — | — | — | F-15E | 右スロットル上限 ＋ |
| `ISA_FC_LimitRightDown` | — | — | — | — | — | F-15E | 右スロットル上限 － |
| `ISA_FC_ApOff` | 3 | 右Ctrl | Z | 右Ctrl | — | F-14B・F-15E | 自動操縦を解除 |
| `ISA_FC_Hook` | H | — | F11 | 右Ctrl | — | 共通 | 着艦フック |
| `ISA_FC_HudBrightnessUp` | 9 | 右Alt | F7 | 右Shift | — | 共通 | HUDを明るくする |
| `ISA_FC_HudBrightnessDown` | 8 | 右Alt | F7 | 右Ctrl | — | 共通 | HUDを暗くする |
| `ISA_FC_HudDayUp` | F9 | 右Alt | F8 | 右Shift | — | F-15E・F-16C 前席 | HUD照明を昼側へ（NIGHT → AUTO → DAY） |
| `ISA_FC_HudDayDown` | F8 | 右Alt | F8 | 右Ctrl | — | F-15E・F-16C 前席 | HUD照明を夜側へ（DAY → AUTO → NIGHT） |
| `ISA_FC_IndicatorLight` | — | — | — | — | — | F-16C | 警告灯・表示灯の明暗切り替え（F-16C） |
| `ISA_FC_IndexerLightUp` | — | — | — | — | — | F-16C | 迎角表示灯を明るくする（F-16C） |
| `ISA_FC_IndexerLightDown` | — | — | — | — | — | F-16C | 迎角表示灯を暗くする（F-16C） |
| `ISA_FC_CockpitLightUp` | 9 | 右Shift | 8 | 右Shift | — | 共通 | 操縦席照明を明るくする |
| `ISA_FC_CockpitLightDown` | 8 | 右Shift | 8 | 右Ctrl | — | 共通 | 操縦席照明を暗くする |
| `ISA_FC_BaroUp` | 2 | 右Alt | F1 | 右Shift | — | 共通 | 高度計の気圧設定 ＋ |
| `ISA_FC_BaroDown` | 1 | 右Alt | F1 | 右Ctrl | — | 共通 | 高度計の気圧設定 － |
| `ISA_FC_HeadingUp` | → | 右Alt | `.` | 右Shift | — | 共通 | 選択方位 ＋ |
| `ISA_FC_HeadingDown` | ← | 右Alt | `.` | 右Ctrl | — | 共通 | 選択方位 － |
| `ISA_FC_CourseUp` | ↑ | 右Alt | `=` | 右Shift | — | 共通 | 選択コース ＋ |
| `ISA_FC_CourseDown` | ↓ | 右Alt | `=` | 右Ctrl | — | 共通 | 選択コース － |
| `ISA_FC_Clock` | — | — | — | — | — | F-14B・F-15E | クロノグラフ（搭乗席） |
| `ISA_FC_StandbyCage` | 0 | 右Alt | F5 | 右Ctrl | — | 共通 | 予備姿勢計の固定・解除 |
| `ISA_FC_StandbyTrimUp` | 4 | 右Alt | F3 | 右Shift | — | F-14B・F-15E 前席 | 予備姿勢計のピッチ補正 ＋ |
| `ISA_FC_StandbyTrimDown` | 3 | 右Alt | F3 | 右Ctrl | — | F-14B・F-15E 前席 | 予備姿勢計のピッチ補正 － |
| `ISA_FC_CautionAck` | Backspace | 右Shift | Backspace | 右Shift | — | F-15E | 主警告灯の確認 |
| `ISA_FC_LampTest` | — | — | — | — | — | F-15E・F-16C | ランプテスト（F-16C） |
| `ISA_FC_MarkPoint` | 7 | 右Ctrl | M | 右Ctrl | — | F-15E | 現在位置を経由地に記録 |
| `ISA_FC_KeypadBrightnessUp` | 7 | 右Shift | 7 | 右Shift | — | F-15E | UFCの明るさ ＋ |
| `ISA_FC_KeypadBrightnessDown` | 6 | 右Shift | 7 | 右Ctrl | — | F-15E | UFCの明るさ － |
| `ISA_FC_PanelNav` | → | 右Ctrl | → | 右Ctrl | — | F-15E | 航法画面を表示 |
| `ISA_FC_PanelInst` | ← | 右Ctrl | ← | 右Ctrl | — | F-15E | 飛行計器を表示 |
| `ISA_FC_PanelTest` | — | — | — | — | — | F-15E | 表示器テスト（F-15E） |
| `ISA_FC_PanelBrightnessUp` | — | — | — | — | — | F-15E | 表示器の明るさ ＋ |
| `ISA_FC_PanelBrightnessDown` | — | — | — | — | — | F-15E | 表示器の明るさ － |
| `ISA_FC_PanelContrastUp` | 9 | 右Ctrl | 9 | 右Shift | — | F-15E | 表示器のコントラスト ＋ |
| `ISA_FC_PanelContrastDown` | 8 | 右Ctrl | 9 | 右Ctrl | — | F-15E | 表示器のコントラスト － |
