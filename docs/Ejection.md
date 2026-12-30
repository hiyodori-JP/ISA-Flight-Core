# 射出座席とパラシュート

機体設定の直下に `m_Ejection` を指定すると、射出座席を使えるようになります。省略した機体の動作は変わりません。機体別のスクリプトは不要です。

操縦席のスイッチ `FC_EJECT` を引くと、キャノピーが飛び、設定した座席が順に射出されます。1.5 秒後にパラシュートが開き、着地すると自動で降ります。降下中はロール操作で旋回できます。

## 設定例（単座機）

```text
m_Ejection ISA_FC_EjectionData "{0000000000000001}" {
 m_aSeats {
  ISA_FC_EjectionSeatData "{0000000000000002}" {
   m_sAttachment "ejection_seat"
  }
 }
 m_sCanopyAttachment "canopy"
}
```

子要素には機体内で一意の ID を指定します。

1. `m_aParts` のうち、座席とキャノピーの部品に `m_sAttachment` で名前を付け、上の設定から同じ名前を参照します。座席のモデルは機体から切り離せるよう、独立した Prefab にします。
2. `m_Cockpit` の `m_aSwitches` に射出ハンドルを追加します。左右に2本ある場合は、同じ ID のスイッチを2つ置きます。

```text
ISA_FC_SwitchData "{0000000000000003}" {
 m_sId "FC_EJECT"
 m_sName "EJECTION HANDLE"
 m_bEmbedded 1
 m_vPosition 0 2.6 5.9
 m_vUp 0 1 0
 m_vOn 0 0 1
 m_fRadius 0.04
 m_iKind 2
 m_iPositions 2
}
```

座席やキャノピーの部品がない機体では、`m_sAttachment` と `m_sCanopyAttachment` を省略できます。その場合は乗員だけが射出されます。

## 複座機

座席を射出する順に並べ、`m_sSlot` に座席名、`m_fDelay` に遅れ（秒）を指定します。空席は射出しません。射出を始められるのは操縦者です。

```text
m_aSeats {
 ISA_FC_EjectionSeatData "{0000000000000002}" {
  m_sSlot "Rear"
  m_sAttachment "ejection_seat_rear"
 }
 ISA_FC_EjectionSeatData "{0000000000000004}" {
  m_sSlot "Pilot"
  m_sAttachment "ejection_seat_front"
  m_fDelay 0.4
 }
}
```

## 項目

| 項目 | 既定値 | 内容 |
| --- | ---: | --- |
| `m_fSeatSpeed` | 20 | ロケットが機体の上方向に加える速さ（m/s） |
| `m_fClearance` | 2.5 | 座席から射出を始める位置までの高さ（m） |
| `m_fFreeFall` | 1.5 | 傘が開き始めるまでの時間（秒） |
| `m_fCanopySpeed` | 15 | キャノピーを飛ばす速さ（m/s） |
| `m_sParachute` | 空 | 別のパラシュートを使う場合の Prefab。`ISA_FC_Parachute.et` を継承し、降下速度などを変更 |

## 同期

- サーバーが操縦者を照合し、パラシュートを出します。降下は乗員のマシンが計算し、0.1 秒ごとにサーバーを通して全員へ送ります。AI の降下はサーバーが計算します。
- 乗員の接続が切れるか、5 秒間位置が届かないと、サーバーが着地まで計算を引き継ぎます。
- 途中参加者には、パラシュートの位置・開き具合と、機体が射出済みかどうかを渡します。
- 射出した機体は、キャノピーと座席がない状態のまま残ります。2回目の射出はできません。

建物の屋根や甲板には着地します。木には当たらず、地面まで降ります。
