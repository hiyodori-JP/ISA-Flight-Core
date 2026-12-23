# Flight Core 入力割り当て監査

標準ゲームのPAK 15本とFlight Coreの196アクション、24コンテキストを照合しました。「ISA Flight Core」の1カテゴリに196項目を掲載しています。[初期キー一覧](Keyboard.md)

```powershell
python -B compare_actions.py --standard-only --game-addons "<Reforgerのインストール先>/addons"
```

| 照合項目 | 結果 |
| --- | --- |
| 左Shift・左Ctrl | スロットル増／減に各1件。他の操作は0件 |
| 左Alt | `ISA_FC_HeadMove` のみ1件 |
| 右Alt／上段1・2 | 0件 |
| 同時に有効になる操作の重複／同一アクションの複数キーボード既定値 | 0件 |
| テンキーの初期割り当て | 0件 |
| 状態選択キーの方向 | 18組で右Shift・右Ctrlとキーの一致、各操作のジョイスティック割り当て枠を検査 |
| 標準ゲームとの重複 | 既存5件と左Altの1件を許容。想定外0件 |
| 入力定義・操作メニュー・文字列の定義GUID重複 | 0件 |
| 英語・日本語の表示名、生成した入力定義・メニューの不整合 | 0件 |
| 今回の既定割り当て差分 | `ISA_FC_Wheel` のバックスラッシュ＋ホイールのみ削除。バックスラッシュの既定割り当ては0件 |

## 標準ゲームとの重複

| キーとFlight Coreの操作 | 標準アクション | 入力の扱い |
| --- | --- | --- |
| X・エアブレーキ | `GetOut`、`JumpOut` | ISA機の移動中は搭乗ガードで降機を拒否。停止後の降機は右Ctrl＋XまたはL3＋Menuを1秒保持。 |
| Z・操縦席リスト／甲板LSOメニュー | `VehicleDoorToggle`、`VehicleTurnOutToggle`、`CharacterProne` | 操縦席ではFlight Coreの入力ガードが標準のドアと身を乗り出す操作を抑止。甲板ではZに伏せの割り当てもある。 |
| 左Alt・`ISA_FC_HeadMove` | `Freelook`、`FreelookReset`、`FreelookToggle` | 標準フリールックの長押し・単押し・二度押しを意図した重複1件として集計。一人称では目の高さとズームを調整し、三人称では見回す。 |

Vの兵装切替は前席専用です。標準の歩兵武器操作・車両兵装切替が有効な間は、標準側を優先します。地上SOFLAMは降機状態で装備品を覗き、入力遮断がない間に右Shift＋セミコロンで照射・測距、右Ctrl＋セミコロンで照射停止を選びます。

### Esc と標準ポーズ

- 標準 `data007.pak` の `Configs/System/chimeraInputCommon.conf` では、`MenuOpen` が Esc とパッドの Menu に割り当てられ、`IngameContext`（優先度10、`Flags 0x2`）から参照されます。`scripts/Game/game.c` の `ArmaReforgerScripted` がメニューのないフレームでこのコンテキストを有効にし、`MenuOpen` を受ける `OnMenuOpen()` がメニューとダイアログの有無を確認してから `PauseMenu` を開きます。`UIConstants.MENU_ACTION_OPEN` はこの `MenuOpen` を指します。`SCR_PauseMenuUI.c` はフォーカス時に `MenuOpen` と `MenuBack` を閉じる操作として登録します。
- 標準の `GlobalContext` は優先度10000でマウスなどの共通入力を持ちます。標準 `MenuContext.conf` は優先度50、`Flags 0x4`（カーソル表示）で `MenuBack` と `MenuOpen` を参照します。優先度が高いコンテキストの `Overlay`（`0x2`）は下位のコンテキストを通し、`Exclusive`（`0x8`）はそこで使う入力の下位での利用を抑止します。標準の `ChatContext`（優先度5000、`0x8`）は `ChatEscape` で入力欄を閉じます。`VONMenuContext` は両ビットを含む `0xa` を使用します。フラグの動作は標準PAKの設定とWorkbenchのフラグ説明で照合しました。[Bohemia Input Manager](https://community.bohemia.net/wiki/Arma_Reforger:Input_Manager?useskin=darkvector&useskin=vector)
- パイロットメニューは優先度10001、`Flags 0` で下位入力を休止します。「項目なし」の通知とキーボードパネルは優先度106、甲板LSOは優先度110の `Flags 0xa` で、既存の `ISA_FC_WheelMenuClose` を使います。コックピットカーソルと再武装は、フォーカス中に優先度120、`Flags 0xa` で標準の `MenuBack` を処理します。甲板側の `ISA_CO_LsoHud.ReadMenu()` には `GetActionTriggered("ISA_FC_WheelMenuClose")` から `CloseMenu()` を呼ぶ処理があります。

静的照合まで実施しました。同時押し、連続した Esc、複数UIを重ねたときの実機動作は未確認です。

## 全アクションの初期割り当て

「—」はその機器の初期割り当てなし。修飾キーとマウスホイールの組み合わせはキー欄に記載します。機体・対象はF-14B、F-15E、F-16Cの設定と入力処理に基づきます。該当する機器や装備、電源、座席などの条件は[操作ガイド](Keyboard.md)を参照してください。

### 操縦

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_PitchDown` | W | — | 共通 | 機首下げ |
| `ISA_FC_PitchUp` | S | — | 共通 | 機首上げ |
| `ISA_FC_RollLeft` | A | — | 共通 | 左ロール |
| `ISA_FC_RollRight` | D | — | 共通 | 右ロール |
| `ISA_FC_YawLeft` | Q | `gamepad0:thumb_left`＋`gamepad0:right_thumb_horizontal-` | 共通 | 左ラダー |
| `ISA_FC_YawRight` | E | `gamepad0:thumb_left`＋`gamepad0:right_thumb_horizontal+` | 共通 | 右ラダー |
| `ISA_FC_ThrottleUp` | 左Shift | `gamepad0:thumb_left`＋`gamepad0:right_trigger` | 共通 | スロットル増 |
| `ISA_FC_ThrottleDown` | 左Ctrl | `gamepad0:thumb_left`＋`gamepad0:left_trigger` | 共通 | スロットル減 |
| `ISA_FC_Brake` | B | — | 共通 | 車輪ブレーキ |
| `ISA_FC_ParkingBrake` | N | `gamepad0:thumb_right`＋`gamepad0:b` | 共通 | パーキングブレーキ |
| `ISA_FC_Leave` | 右Ctrl＋X | `gamepad0:thumb_left`＋`gamepad0:menu` | 共通 | 降機（停止中に1秒長押し） |
| `ISA_FC_Airbrake` | X | `gamepad0:y` | 共通 | エアブレーキ（移動中） |
| `ISA_FC_EngineStart` | F4 | — | 共通 | エンジン始動 |
| `ISA_FC_EngineIdle` | 右Shift＋I | — | F-16C | IDLEに入れる（F-16C） |
| `ISA_FC_EngineStop` | 右Ctrl＋I | — | 共通 | エンジン停止／CUTOFF |
| `ISA_FC_GearDown` | 右Shift＋G | — | 共通 | 脚を展開 |
| `ISA_FC_GearUp` | 右Ctrl＋G | — | 共通 | 脚を格納 |
| `ISA_FC_FlapsExtend` | 右Shift＋F | — | 共通 | フラップを全展開 |
| `ISA_FC_FlapsRetract` | 右Ctrl＋F | — | 共通 | フラップを格納 |
| `ISA_FC_CanopyOpen` | 右Shift＋C | — | 共通 | キャノピーを開く |
| `ISA_FC_CanopyClose` | 右Ctrl＋C | — | 共通 | キャノピーを閉じる |

### 電源・表示器

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_MainPowerOn` | 右Shift＋M | `gamepad0:thumb_right`＋`gamepad0:right_trigger` | 共通・前席 | 主電源 ON／簡易給電 |
| `ISA_FC_MainPowerOff` | 右Ctrl＋M | `gamepad0:thumb_right`＋`gamepad0:left_trigger` | 共通・前席 | 主電源 OFF |
| `ISA_FC_DisplayPowerOn` | 右Shift＋P | — | F-14B・F-15E 前後席 | 表示器をON（F-14B／F-15E） |
| `ISA_FC_DisplayPowerOff` | 右Ctrl＋P | — | F-14B・F-15E 前後席 | 表示器をOFF（F-14B／F-15E） |
| `ISA_FC_DisplayBright` | 右Shift＋5 | — | F-14B・F-15E 前後席 | 表示器を明るくする（F-14B／F-15E） |
| `ISA_FC_DisplayDim` | 右Ctrl＋5 | — | F-14B・F-15E 前後席 | 表示器を暗くする（F-14B／F-15E） |

### 機体システム

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_SweepMode` | 右Ctrl＋End | — | F-14B | 主翼後退角 AUTO / MAN（F-14B） |
| `ISA_FC_SweepForward` | 右Ctrl＋↑ | — | F-14B | 主翼を前進（F-14B・手動） |
| `ISA_FC_SweepAft` | 右Ctrl＋↓ | — | F-14B | 主翼を後退（F-14B・手動） |
| `ISA_FC_ApOff` | 右Ctrl＋A | — | 共通 | 自動操縦を解除 |
| `ISA_FC_ApAttitude` | 右Ctrl＋W | — | F-14B・F-15E | 自動操縦・姿勢保持（F-14B／F-15E） |
| `ISA_FC_ApAltitude` | 右Ctrl＋S | — | F-14B・F-15E | 自動操縦・高度保持（F-14B／F-15E） |
| `ISA_FC_ApHeading` | 右Ctrl＋D | — | F-15E | ロール・方位保持（F-15E） |
| `ISA_FC_ApBank` | 右Ctrl＋Q | — | F-15E | ロール・姿勢保持（F-15E） |
| `ISA_FC_ApNavigation` | 右Ctrl＋V | — | F-15E | ロール・航法追従（F-15E） |
| `ISA_FC_PitchTrimUp` | 右Shift＋↓ | — | F-15E | ピッチトリム・機首上げ（F-15E） |
| `ISA_FC_PitchTrimDown` | 右Shift＋↑ | — | F-15E | ピッチトリム・機首下げ（F-15E） |
| `ISA_FC_RollTrimDown` | 右Shift＋← | — | F-15E | ロールトリム・左（F-15E） |
| `ISA_FC_RollTrimUp` | 右Shift＋→ | — | F-15E | ロールトリム・右（F-15E） |
| `ISA_FC_YawTrimDown` | 右Shift＋[ | — | F-15E | ラダートリム・左（F-15E） |
| `ISA_FC_YawTrimUp` | 右Shift＋] | — | F-15E | ラダートリム・右（F-15E） |
| `ISA_FC_LandingLightsOn` | 右Shift＋L | — | 共通 | 着陸灯を点灯 |
| `ISA_FC_LandingLightsOff` | 右Ctrl＋L | — | 共通 | 着陸灯を消灯 |
| `ISA_FC_BeaconOn` | 右Shift＋B | — | 共通 | 衝突防止灯を点灯 |
| `ISA_FC_BeaconOff` | 右Ctrl＋B | — | 共通 | 衝突防止灯を消灯 |
| `ISA_FC_PositionLightsOn` | 右Shift＋N | — | F-14B・F-15E | 航法灯を点灯（F-14B／F-15E） |
| `ISA_FC_PositionLightsOff` | 右Ctrl＋N | — | F-14B・F-15E | 航法灯を消灯（F-14B／F-15E） |
| `ISA_FC_HookDown` | 右Shift＋H | — | 共通 | 着艦フックを展開 |
| `ISA_FC_HookUp` | 右Ctrl＋H | — | 共通 | 着艦フックを格納 |
| `ISA_FC_ProbeExtend` | 右Shift＋T | — | 給油プローブ対応機 | 給油プローブを展開 |
| `ISA_FC_ProbeRetract` | 右Ctrl＋T | — | 給油プローブ対応機 | 給油プローブを格納 |
| `ISA_FC_EngineLeft` | — | — | F-14B・F-15E | 左エンジン始動・停止（F-14B／F-15E） |
| `ISA_FC_EngineRight` | — | — | F-14B・F-15E | 右エンジン始動・停止（F-14B／F-15E） |
| `ISA_FC_GeneratorLeft` | — | — | F-14B・F-15E | 左発電機（F-14B／F-15E） |
| `ISA_FC_GeneratorRight` | — | — | F-14B・F-15E | 右発電機（F-14B／F-15E） |
| `ISA_FC_FuelFeedLeft` | — | — | F-15E | 左燃料供給（F-15E） |
| `ISA_FC_FuelFeedRight` | — | — | F-15E | 右燃料供給（F-15E） |
| `ISA_FC_ThrottleLeftUp` | — | — | F-14B・F-15E | 左スロットル増（F-14B／F-15E） |
| `ISA_FC_ThrottleLeftDown` | — | — | F-14B・F-15E | 左スロットル減（F-14B／F-15E） |
| `ISA_FC_ThrottleRightUp` | — | — | F-14B・F-15E | 右スロットル増（F-14B／F-15E） |
| `ISA_FC_ThrottleRightDown` | — | — | F-14B・F-15E | 右スロットル減（F-14B／F-15E） |
| `ISA_FC_LimitLeftUp` | — | — | F-15E | 左スロットル上限 ＋（F-15E） |
| `ISA_FC_LimitLeftDown` | — | — | F-15E | 左スロットル上限 －（F-15E） |
| `ISA_FC_LimitRightUp` | — | — | F-15E | 右スロットル上限 ＋（F-15E） |
| `ISA_FC_LimitRightDown` | — | — | F-15E | 右スロットル上限 －（F-15E） |

### 計器・航法

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_HudBrightnessUp` | 右Shift＋8 | — | 共通 | HUDを明るくする |
| `ISA_FC_HudBrightnessDown` | 右Ctrl＋8 | — | 共通 | HUDを暗くする |
| `ISA_FC_HudDayUp` | 右Shift＋J | — | F-15E・F-16C 前席 | HUD照明を昼側へ（NIGHT → AUTO → DAY）（F-15E／F-16C） |
| `ISA_FC_HudDayDown` | 右Ctrl＋J | — | F-15E・F-16C 前席 | HUD照明を夜側へ（DAY → AUTO → NIGHT）（F-15E／F-16C） |
| `ISA_FC_CockpitLightUp` | 右Shift＋9 | — | 共通 | 操縦席照明を明るくする |
| `ISA_FC_CockpitLightDown` | 右Ctrl＋9 | — | 共通 | 操縦席照明を暗くする |
| `ISA_FC_BaroUp` | 右Shift＋コンマ | — | 共通 | 高度計の気圧設定 ＋ |
| `ISA_FC_BaroDown` | 右Ctrl＋コンマ | — | 共通 | 高度計の気圧設定 － |
| `ISA_FC_HeadingUp` | 右Shift＋ピリオド | — | 共通 | 選択方位 ＋ |
| `ISA_FC_HeadingDown` | 右Ctrl＋ピリオド | — | 共通 | 選択方位 － |
| `ISA_FC_CourseUp` | 右Shift＋＝ | — | 共通 | 選択コース ＋ |
| `ISA_FC_CourseDown` | 右Ctrl＋＝ | — | 共通 | 選択コース － |
| `ISA_FC_StandbyCage` | 右Ctrl＋Backspace | — | 共通 | 予備姿勢計の固定・解除 |
| `ISA_FC_StandbyTrimUp` | 右Shift＋− | — | F-14B・F-15E 前席 | 予備姿勢計のピッチ補正 ＋（F-14B／F-15E） |
| `ISA_FC_StandbyTrimDown` | 右Ctrl＋− | — | F-14B・F-15E 前席 | 予備姿勢計のピッチ補正 －（F-14B／F-15E） |
| `ISA_FC_IndicatorLight` | — | — | F-16C | 警告灯・表示灯の明暗切り替え（F-16C） |
| `ISA_FC_IndexerLightUp` | — | — | F-16C | 迎角表示灯を明るくする（F-16C） |
| `ISA_FC_IndexerLightDown` | — | — | F-16C | 迎角表示灯を暗くする（F-16C） |
| `ISA_FC_LampTest` | — | — | F-16C | ランプテスト（F-16C） |
| `ISA_FC_PanelContrastUp` | 右Shift＋0 | — | F-14B／F-15E前席 | 表示器のコントラスト ＋（F-14B／F-15E前席） |
| `ISA_FC_PanelContrastDown` | 右Ctrl＋0 | — | F-14B／F-15E前席 | 表示器のコントラスト －（F-14B／F-15E前席） |
| `ISA_FC_CautionAck` | 右Shift＋Backspace | — | F-15E | 主警告灯の確認（F-15E） |
| `ISA_FC_MarkPoint` | 右Ctrl＋Insert | — | F-15E | 現在位置を経由地に記録（F-15E） |
| `ISA_FC_KeypadBrightnessUp` | 右Shift＋7 | — | F-15E | UFCの明るさ ＋（F-15E） |
| `ISA_FC_KeypadBrightnessDown` | 右Ctrl＋7 | — | F-15E | UFCの明るさ －（F-15E） |
| `ISA_FC_PanelNav` | 右Ctrl＋→ | — | F-15E 前席 | 航法画面を表示（F-15E） |
| `ISA_FC_PanelInst` | 右Ctrl＋← | — | F-15E 前席 | 飛行計器を表示（F-15E） |
| `ISA_FC_PanelBrightnessUp` | — | — | F-15E 前席 | 表示器の明るさ ＋（F-15E） |
| `ISA_FC_PanelBrightnessDown` | — | — | F-15E 前席 | 表示器の明るさ －（F-15E） |

### 兵装

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_KeyboardTrigger` | 右Ctrl＋Space | — | F-14B・F-15E 前席 | 引き金（キーボード・F-14B／F-15E） |
| `ISA_FC_Release` | 右Shift＋V | `gamepad0:thumb_left`＋`gamepad0:x` | 兵装対応機 | 兵装発射・投下 (WPN REL) |
| `ISA_FC_MasterAA` | 右Shift＋A | — | 兵装対応機 | 空対空（A-A） |
| `ISA_FC_MasterAG` | 右Shift＋S | — | 兵装対応機 | 空対地（A-G） |
| `ISA_FC_Dogfight` | 右Shift＋D | — | 兵装対応機 | DOGFIGHT |
| `ISA_FC_MissileOverride` | 右Shift＋W | — | 兵装対応機 | MSL OVRD |
| `ISA_FC_MasterArmOn` | 右Shift＋E | — | 兵装対応機 | マスターアームをARM |
| `ISA_FC_MasterArmOff` | 右Ctrl＋E | — | 兵装対応機 | マスターアームをSAFE |
| `ISA_FC_WeaponStep` | V | `mouse:button3` | 兵装対応機・操縦席 | 兵装選択（操縦席） |
| `ISA_FC_SubMode` | 右Shift＋Q | — | 兵装対応機 | 投下サブモード（操縦席） |
| `ISA_FC_Decoys` | F1 | — | 兵装対応機 | チャフ・フレア散布（キーボード・HOTAS） |

### センサー

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_AirScopeShow` | 右Shift＋R | — | F-14B・F-15E 前後席 | レーダー画面を表示（F-14B／F-15E） |
| `ISA_FC_AirScopeHide` | 右Ctrl＋R | — | F-14B・F-15E 前後席 | レーダー画面を非表示（F-14B／F-15E） |
| `ISA_FC_EcmToggle` | 6 | — | 共通 | ECM オン／オフ（F-16Cは送信許可／待機） |
| `ISA_FC_Soi` | 右Shift＋Tab | `gamepad0:thumb_left`＋`gamepad0:pad_left`／`gamepad0:thumb_left`＋`gamepad0:right_thumb_vertical+` | センサー対応機 | 操作するセンサーを切替（SOI・操縦席） |
| `ISA_FC_CursorUp` | ↑ | — | センサー対応機・対応する席 | カーソル 上 / F-15E 後席第4画面切替 |
| `ISA_FC_CursorDown` | ↓ | — | センサー対応機・対応する席 | カーソル 下 / F-15E 中央画面切替 |
| `ISA_FC_CursorLeft` | ← | — | センサー対応機・対応する席 | カーソル 左 / F-15E 左画面切替 |
| `ISA_FC_CursorRight` | → | — | センサー対応機・対応する席 | カーソル 右 / F-15E 右画面切替 |
| `ISA_FC_Designate` | I | `gamepad0:thumb_left`＋`gamepad0:pad_up`／`mouse:button4`／`gamepad0:thumb_left`＋`gamepad0:shoulder_right` | センサー対応機・対応する席 | TMS 上 (指定) |
| `ISA_FC_Reject` | O | `gamepad0:thumb_left`＋`gamepad0:pad_down`／`gamepad0:thumb_left`＋`gamepad0:shoulder_left` | センサー対応機・対応する席 | TMS 下 (解除) |
| `ISA_FC_TargetStep` | 右Shift＋Enter | `gamepad0:thumb_left`＋`gamepad0:pad_right`／`gamepad0:thumb_left`＋`gamepad0:right_thumb_vertical-` | センサー対応機・対応する席 | TMS 右（次の目標／長押しでセンサー操作） |
| `ISA_FC_RadarMode` | R | — | センサー対応機・対応する席 | レーダーモード |
| `ISA_FC_ScopeDown` | − | — | レーダー対応機・対応する席 | レーダー表示距離を縮小 |
| `ISA_FC_ScopeUp` | ＝ | — | レーダー対応機・対応する席 | レーダー表示距離を拡大 |
| `ISA_FC_Azimuth` | 右Ctrl＋[ | — | センサー対応機・対応する席 | レーダー走査幅 |
| `ISA_FC_Bars` | 右Ctrl＋] | — | センサー対応機・対応する席 | レーダーバー数 |
| `ISA_FC_AntennaUp` | ] | — | センサー対応機・対応する席 | ANT ELEV 上 / ズーム |
| `ISA_FC_AntennaDown` | [ | — | センサー対応機・対応する席 | ANT ELEV 下 / ズーム |
| `ISA_FC_LaserOn` | 右Shift＋セミコロン | — | F-15E・F-16C／地上SOFLAM | 機上レーザー許可（F-15E／F-16C）／SOFLAM照射開始・測距 |
| `ISA_FC_LaserOff` | 右Ctrl＋セミコロン | — | F-15E・F-16C／地上SOFLAM | 機上レーザー禁止（F-15E／F-16C）／SOFLAM照射停止 |
| `ISA_FC_SnowplowOn` | 右Shift＋Y | — | F-15E・F-16C ポッド搭載時 | スノープラウを開始（F-15E／F-16C） |
| `ISA_FC_SnowplowOff` | 右Ctrl＋Y | — | F-15E・F-16C ポッド搭載時 | スノープラウを解除（F-15E／F-16C） |
| `ISA_FC_PodOperate` | 右Shift＋アポストロフィ | — | F-15E・F-16C ポッド搭載時 | 照準ポッドを作動（F-15E／F-16C） |
| `ISA_FC_PodHold` | 右Ctrl＋アポストロフィ | — | F-15E・F-16C ポッド搭載時 | 照準ポッドを待機（F-15E／F-16C） |
| `ISA_FC_Soflam` | — | `gamepad0:thumb_left`＋`gamepad0:right_trigger` | 地上 SOFLAM | SOFLAMの測距・マーキング（追加入力） |
| `ISA_FC_SoflamZoom` | 右Ctrl＋ホイール | — | 地上 SOFLAM | SOFLAM ズーム |

### 視点・表示器

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_Cursor` | — | `mouse:button2` | F-16C | 操縦席カーソルの切替（マウス） |
| `ISA_FC_CockpitPanelShow` | 右Shift＋K | — | 共通 | 操縦席カーソル／キーボードパネルを表示 |
| `ISA_FC_CockpitPanelHide` | 右Ctrl＋K | — | 共通 | 操縦席カーソル／キーボードパネルを非表示 |
| `ISA_FC_PanelPrevious` | 右Shift＋Page Up | `gamepad0:thumb_right`＋`gamepad0:pad_up` | F-14B・F-15E 前後席 | パネルの前の操作項目を選択（F-14B／F-15E） |
| `ISA_FC_PanelNext` | 右Shift＋Page Down | `gamepad0:thumb_right`＋`gamepad0:pad_down` | F-14B・F-15E 前後席 | パネルの次の操作項目を選択（F-14B／F-15E） |
| `ISA_FC_PanelDecrease` | 右Ctrl＋Page Down | `gamepad0:thumb_right`＋`gamepad0:pad_left` | F-14B・F-15E 前後席 | 選択したパネル項目を減少（F-14B／F-15E） |
| `ISA_FC_PanelIncrease` | 右Ctrl＋Page Up | `gamepad0:thumb_right`＋`gamepad0:pad_right` | F-14B・F-15E 前後席 | 選択したパネル項目を増加／作動（F-14B／F-15E） |
| `ISA_FC_OverlayShow` | 右Shift＋U | — | 共通 | MFD／RWR補助表示を表示 |
| `ISA_FC_OverlayHide` | 右Ctrl＋U | — | 共通 | MFD／RWR補助表示を非表示 |
| `ISA_FC_HudOpacity` | 右Shift＋Delete | — | 共通 | MFD / RWR 補助表示の背景不透明度 |
| `ISA_FC_HeadMove` | 左Alt | — | 共通 | 一人称はマウス上下で目の高さ、標準の `MouseWheel` でズームを調整。離しても保持。三人称は見回し |
| `ISA_FC_SoloRearView` | 右Shift＋O | — | F-14B・F-15E 単独搭乗 | 1人搭乗時に後席を表示（F-14B／F-15E） |
| `ISA_FC_SoloFrontView` | 右Ctrl＋O | — | F-14B・F-15E 単独搭乗 | 1人搭乗時に前席を表示（F-14B／F-15E） |
| `ISA_FC_HeadReset` | 右Shift＋Home | — | 共通 | 視点リセット |
| `ISA_FC_LookUp` | — | `mouse:y_rel-` | 共通 | 視点 上 |
| `ISA_FC_LookDown` | — | `mouse:y_rel+` | 共通 | 視点 下 |
| `ISA_FC_LookLeft` | — | `mouse:x_rel-` | 共通 | 視点 左 |
| `ISA_FC_LookRight` | — | `mouse:x_rel+` | 共通 | 視点 右 |
| `ISA_FC_Click` | — | `mouse:button0`／`gamepad0:a` | 共通 | コックピット操作／引き金（マウス） |
| `ISA_FC_Wheel` | 右Ctrl＋ホイール | — | 共通 | コックピットのノブを回転。HeadMove中は無効 |

### 補給

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_Rearm` | 右Shift＋Insert | `gamepad0:thumb_left`＋`gamepad0:y` | 共通 | 補給画面 |
| `ISA_FC_UiPick` | — | `mouse:button0`／`gamepad0:a` | 共通 | 補給画面 選択 |
| `ISA_FC_PadUp` | — | `gamepad0:thumb_left`＋`gamepad0:pad_up` | 補給画面 | 補給画面で上に移動 |
| `ISA_FC_PadDown` | — | `gamepad0:thumb_left`＋`gamepad0:pad_down` | 補給画面 | 補給画面で下に移動 |
| `ISA_FC_PadLeft` | — | `gamepad0:thumb_left`＋`gamepad0:pad_left` | 補給画面 | 補給画面で左に移動・減少 |
| `ISA_FC_PadRight` | — | `gamepad0:thumb_left`＋`gamepad0:pad_right` | 補給画面 | 補給画面で右に移動・増加 |

### Carrier Ops(LSO)

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_LsoMenu` | Z | — | 艦上運用／対応する操縦席 | パイロット／甲板LSOメニューの開閉 |
| `ISA_FC_WheelMenuUp` | ↑ | `gamepad0:pad_up` | 操縦席リスト | パイロットメニューの前の項目を選択 |
| `ISA_FC_WheelMenuDown` | ↓ | `gamepad0:pad_down` | 操縦席リスト | パイロットメニューの次の項目を選択 |
| `ISA_FC_WheelMenuExecute` | Enter | `gamepad0:x` | 操縦席リスト | 選択中のパイロットメニュー項目を実行 |
| `ISA_FC_WheelMenuClose` | Esc | — | 操縦席リスト／甲板LSO／キーボードパネル | パイロットメニュー・LSOメニュー・キーボードパネルを閉じる |
| `ISA_FC_WheelMenuScroll` | — | `mouse:wheel` | 操縦席リスト | パイロットメニューをスクロール |
| `ISA_FC_ToggleLsoDisplay` | 右Ctrl＋Home | — | 艦上運用／対応する操縦席 | LSO監視表示／操縦席の進入表示を切替 |
| `ISA_FC_CatapultLaunch` | 右Ctrl＋Enter | — | 艦上運用／対応する操縦席 | カタパルト要請／取消 |
| `ISA_FC_LsoClear` | 右Ctrl＋↑ | — | 甲板LSOメニュー | LSO 着艦許可 |
| `ISA_FC_LsoHold` | 右Ctrl＋↓ | — | 甲板LSOメニュー | LSO 着艦保留 |
| `ISA_FC_LsoCallBall` | 右Ctrl＋← | — | 甲板LSOメニュー | LSO ボールの視認要請 |
| `ISA_FC_LsoWaveOff` | 右Ctrl＋→ | — | 甲板LSOメニュー | LSO 着艦復行 |

### ゲームパッド・スティック（HOTAS）

| アクション | キー | マウス・パッド | 機体・対象 | 用途 |
| --- | --- | --- | --- | --- |
| `ISA_FC_Engine` | — | `gamepad0:thumb_right`＋`gamepad0:x` | 共通 | エンジン始動／停止（F-16Cは始動専用、停止はアイドルでカットオフ）（ゲームパッド） |
| `ISA_FC_IdleCutoff` | — | `gamepad0:thumb_left`＋`gamepad0:view` | F-16C | アイドル / カットオフ（F-16C）（ゲームパッド） |
| `ISA_FC_Gear` | — | `gamepad0:thumb_right`＋`gamepad0:shoulder_right` | 共通 | 降着装置（脚）（ゲームパッド） |
| `ISA_FC_Flaps` | — | `gamepad0:thumb_right`＋`gamepad0:y` | 共通 | フラップ（ゲームパッド） |
| `ISA_FC_Hud` | — | `gamepad0:thumb_right`＋`gamepad0:view` | 共通 | MFD / RWR 補助表示の切替（ゲームパッド） |
| `ISA_FC_KeyboardPanel` | — | `gamepad0:thumb_right`＋`gamepad0:a` | F-14B・F-15E 前後席 | キーボードパネルを開閉（F-14B／F-15E）（ゲームパッド） |
| `ISA_FC_PitchAxis` | — | `gamepad0:left_thumb_vertical-`／`gamepad0:left_thumb_vertical+` | 共通 | ピッチ軸 (スティック) |
| `ISA_FC_RollAxis` | — | `gamepad0:left_thumb_horizontal-`／`gamepad0:left_thumb_horizontal+` | 共通 | ロール軸 (スティック) |
| `ISA_FC_PadMod` | — | `gamepad0:thumb_left` | 共通 | ゲームパッドの修飾操作（先に押す） |
| `ISA_FC_PadA` | — | `gamepad0:thumb_left`＋`gamepad0:a` | 兵装対応機 | チャフ・フレア散布（パッド修飾） |
| `ISA_FC_PadB` | — | `gamepad0:thumb_left`＋`gamepad0:b` | 兵装対応機 | 次の兵装を選択（パッド修飾） |
| `ISA_FC_Trigger` | — | `gamepad0:thumb_left`＋`gamepad0:thumb_right` | 兵装対応機 | 引き金（パッド・HOTAS） |
| `ISA_FC_YawAxis` | — | — | 共通 | ラダー軸 (ペダル / ひねり) |
| `ISA_FC_ThrottleAxis` | — | — | 共通 | スロットル軸 |
| `ISA_FC_ThrottleLeftAxis` | — | — | F-14B・F-15E | 左スロットル軸（F-14B／F-15E） |
| `ISA_FC_ThrottleRightAxis` | — | — | F-14B・F-15E | 右スロットル軸（F-14B／F-15E） |
| `ISA_FC_BrakeAxis` | — | — | 共通 | 車輪ブレーキ軸 (トーブレーキ) |
| `ISA_FC_BrakeLeftAxis` | — | — | 共通 | 左車輪ブレーキ軸 |
| `ISA_FC_BrakeLeft` | — | — | 共通 | 左車輪ブレーキ |
| `ISA_FC_BrakeRightAxis` | — | — | 共通 | 右車輪ブレーキ軸 |
| `ISA_FC_BrakeRight` | — | — | 共通 | 右車輪ブレーキ |
| `ISA_FC_CursorAxisX` | — | `gamepad0:thumb_right`＋`gamepad0:right_thumb_horizontal+`／`gamepad0:thumb_right`＋`gamepad0:right_thumb_horizontal-` | センサー対応機・対応する席 | カーソル軸 左右 |
| `ISA_FC_CursorAxisY` | — | `gamepad0:thumb_right`＋`gamepad0:right_thumb_vertical+`／`gamepad0:thumb_right`＋`gamepad0:right_thumb_vertical-` | センサー対応機・対応する席 | カーソル軸 上下 |
| `ISA_FC_CmsAft` | — | — | F-16C | CMS 後（F-16C・ECM / CMDS 同意） |
| `ISA_FC_CmsRight` | — | — | F-16C | CMS 右（F-16C・ECM 待機 / 自動散布同意解除） |
| `ISA_FC_Hold` | — | — | F-16C | コックピット スイッチ長押し（F-16C） |
