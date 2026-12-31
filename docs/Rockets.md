# 無誘導ロケット

兵装の種類 `ROCKET`（`m_eKind 5`）は、機首方向に発射する無誘導ロケットです。飛行は既存の兵装と同じ計算（推力、抗力、重力）で、誘導はしません。

- 空対地モードで選択し、兵装発射ボタンを押すたびに1発発射します。押し続けると 0.12 秒ごとに連射します。マスターアームが必要です。
- HUD には、次の1発を今発射した場合の着弾点（CCIP の照準環）と距離を表示します。慣性航法装置が使えるとき（爆弾の照準と同じ条件）だけ表示します。計算は 0.1 秒ごとで、その間は機体の移動分だけずらします。地形だけを見るので、建物や車両への命中は考慮しません。
- `m_fArmTime` 以内に何かに当たった弾は爆発しません。
- 着弾時、`m_sWarhead` に指定したゲーム本体の弾頭 Prefab を起爆します。省略時、またはトリガーを持たない Prefab では従来どおり `m_iCharges` 個の TM-62 相当の爆薬を使います。

## 設定例（ハイドラ70と7連装ポッド）

```text
ISA_FC_WeaponData "{...}" {
 m_sId "HYDRA70"
 m_eKind 5
 m_fLength 1.5
 m_fMass 15
 m_fDiameter 0.07
 m_fDragCoefficient 0.4
 m_fPropellant 3.2
 m_fBoostThrust 6000
 m_fBoostTime 1.1
 m_fBattery 30
 m_fArmTime 0.3
 m_fDamage 60
 m_fBlastRadius 8
 m_iCharges 1
 m_sWarhead "{E010E4F56E16252C}Prefabs/Weapons/Warheads/Warhead_Hydra70_HE_M229.et"
}
ISA_FC_StoreData "{...}" {
 m_sId "LAU68"
 m_sCode "LAU68"
 m_sName "LAU-68 (7 x Hydra 70)"
 m_sWeapon "HYDRA70"
 m_iCount 7
 m_fMass 36
 m_fDrag 0.002
 m_sRack "（ポッドのPrefab）"
}
```

`m_sModel` を空にすると、飛行中のロケットは光跡だけで表示され、ポッドの中のロケットは描画しません。

## 標準の19連装ポッド

COREの `ISA_FC_Weapons.conf` に、ロケット `HYDRA70` と19連装ポッド `LAU61`（LAU-61、19発）を用意しています。機体側はステーションの `m_sAllowed` に `LAU61` を加えるだけで使えます。

- ポッドのモデル: `Assets/Weapons/Ammo/LAU-61`（[tools/gen_lau61.py](../tools/gen_lau61.py) が書き出す自作モデル。寸法は公開値の全長1.68 m、直径0.403 m）
- Prefab: `Prefabs/Weapons/Ammo/LAU-61/ISA_FC_Missile_LAU61.et`
- `m_sModel` は空なので、飛行中は光跡だけを表示します。
