# BF1 可部署攻城炮（Deployable BL 9.2 Siege Gun）

把《战地1》支援兵的 **迫击炮（高爆）** 改成可以放下来的 **BL 9.2 攻城炮**（游戏内英文名 BL 9.2 Siege Gun，资产名 `GBR_BL9`）：拿出装备 → 放下 → 按 E 上炮开火。

- 不新建资产，不加新解锁项
- 和野战炮版一样要手动补动画资源，BL9 只要补 **1 个**
- **只能在本来就有 BL9 的地图上用**，其他地图会闪退（原因见下文）
- 离线版实测通过：凡尔登高地（征服）。其他地图是按动画库推算的，没有逐张进游戏测

同系列：[BF1-Deployable-MG](https://github.com/luochenggongcn/BF1-Deployable-MG)（机枪）、[BF1-Deployable-FK96](https://github.com/luochenggongcn/BF1-Deployable-FK96)（野战炮）。

> **English summary**
> Point the `Vehicle` field of the HE mortar's `VehicleProjectileEntityData`
> (`Gameplay/Gadgets/Support/Mortar/Mortar_HE`) at `Xpack1/Gameplay/Vehicles/GBR_BL9/GBR_BL9`,
> run **Bundle Manager → Complete Bundles**, then add one BL9 `AnimTrackData` RES to
> `weaponsbundlecommon` by hand. Works only on maps whose animation bank already contains the BL9
> (e.g. Verdun Heights); elsewhere the game crashes. Offline use only.

## 能用的地图

凡尔登高地（实测）、庞然暗影、尼维尔之夜、苏瓦松、决裂、法乌克斯要塞、武普库夫山口、察里津、窝瓦河、泽布吕赫、阿奇巴巴、索姆河、卡波雷托

除凡尔登高地外，都是看这张图的动画库里有没有 BL9 要用的动画推算的。亚眠实测会闪退。

炮身很大，放之前找一块开阔的平地。

## 需要的东西

| 东西 | 说明 |
|---|---|
| 《战地1》PC 版 | 能用 `-dataPath "ModData/Editor"` 加载 Frosty 生成的 ModData |
| Frosty Editor 1.0.6.3 | BF1 配置 |
| Bundle Manager 插件 | 需要为 BF1 改过，改动点见 [机枪版说明](https://github.com/luochenggongcn/BF1-Deployable-MG#bundle-manager-在-bf1-上要改的地方) |
| 往资源包里加 RES 的办法 | 本仓库脚本用 FrostyMcpPlugin + Python 3 + `pip install mcp` |

## 安装步骤

### 1. 改 `Vehicle` 字段

资产 `Gameplay/Gadgets/Support/Mortar/Mortar_HE`，对象 `VehicleProjectileEntityData`
（实例 GUID `75ac3b23-4d9c-88d1-baa4-52f32abfdd4d`），`Vehicle` 指向：

| 项 | 值 |
|---|---|
| 资产 | `Xpack1/Gameplay/Vehicles/GBR_BL9/GBR_BL9` |
| file GUID | `86193936-7a6d-4adf-821d-c4fbb1977f1f` |
| class GUID | `efb07b81-bba3-413e-af40-221cc104c21d` |

BL9 蓝图本身保持原版即可。

### 2. 补全资源包

**Tools → Bundle Manager → Complete Bundles**。⚠️ **绝对不要点 Clear Bundles。**

### 3. 补 1 个动画资源

把下面这个 **RES** 加进 `win32/gameplay/weapons/bundling/weaponsbundlecommon`：

```
xpack1/gameplay/vehicles/gbr_bl9/animtrackdata/4ed337c3-2371-420b-9ca8-48dedb421c92_propertytrack_01
```

**以后每次重跑 Complete Bundles，都要重新加。**

### 4. 保存、生成、进游戏

Ctrl+S → 工具栏 **Launch** → 用 `-dataPath "ModData/Editor"` 启动游戏，进上面列表里的地图。
支援兵带「迫击炮（高爆）」，按 4 拿出，放下。炮会出现在你站的位置，按 E 上炮开火，炮上可以切换高爆、毒气、烟雾三种炮弹。

## 用脚本做（可选）

先打开 Frosty 和你的项目：

```powershell
$env:FROSTY_MCP_SERVER = "<FrostyMcpPlugin 目录>\MCP_Server\mcp_frosty.py"
```

```powershell
python apply_bl9.py vehicle
```

在 Frosty 里手动跑 Complete Bundles，然后：

```powershell
python apply_bl9.py res
```

再 Ctrl+S、Launch。

想要加强版数值，在 Complete Bundles **之前** 多跑一条：

```powershell
python apply_bl9.py buffs
```

| 数值 | 原版 | 加强后 |
|---|---|---|
| 迫击炮装备冷却（秒） | 45 | 5 |
| 高爆弹装填（秒） | 10 | 0.5 |
| 毒气弹、烟雾弹装填（秒） | 10 | 0.5 |
| 高爆弹爆炸伤害 | 100 | 200 |
| 满伤范围（米） | 3 | 5 |
| 爆炸半径（米） | 9 | 20 |
| 冲击波范围（米） | 15 | 30 |
| 直接命中伤害 | 20，远处降到 10 | 固定 20 |

装填在游戏里有动画，实际间隔可能比 0.5 秒长。数值改在 BL9 的武器数据上，地图自带的 BL9 也会一起变。加强版各项的实际效果没有逐项验证。

## 为什么换地图就闪退

《战地1》没有“每辆载具自带一套动画”这回事：士兵和载具的动画都编译进每张地图自己的动画库（`*_win32_antstate`）。
载具蓝图通过 `AntRef.AssetGuid` 引用动画库里的对象，地图的库里没有这个对象，游戏就会空指针闪退。

| 情况 | 结果 |
|---|---|
| BL9 在凡尔登高地（库里有） | 正常放置、开火 |
| BL9 在亚眠（缺 3 个对象：`Howitzer_SteeringMeshProxy_Active`、`Game.Vehicle.Reload`、`Howitzer_CannonYaw`） | 放下后闪退，`BF1OFFLINE+0xe18144` |
| 野战炮在凡尔登高地（缺 1 个对象） | 放下约 10 秒后闪退，`BF1OFFLINE+0x6b70a1` |

所以这个问题靠往资源包里加文件解决不了。试过把缺的 3 个对象直接写进亚眠的动画库，结果地图载入时就闪退，目前没有打通。

## 已知限制

- 占用高爆迫击炮这个装备，和机枪版、野战炮版三选一；空爆迫击炮不受影响。
- 部署界面的名称和图标仍是迫击炮的。
- 用 BF1BOT 的话建议禁止机器人使用 `U_Mortar_HE`。

## 致谢与许可

- B站 UP 主 [**bili_19547018715**](https://www.bilibili.com/video/BV1GQ1yzLEXg)

说明文档和 `apply_bl9.py` 以 MIT 许可发布（见 `LICENSE`）。游戏资源版权归 EA / DICE 所有。

**仅限离线单机使用，请勿用于任何联网对战。**
