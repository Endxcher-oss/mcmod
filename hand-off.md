# 魔法原质数据包 · Hand-off

> 最后更新：2026-11-28 14:26（Asia/Shanghai）
> 项目根目录：`/home/Endxcher/project/mcmod`

## 0. 一句话状态

Minecraft **Java 26.3** 数据包已全部实现并安装进本机世界：敌对生物被玩家击杀有几率掉落「魔法原质」，8 个原质 + 书合成「空的附魔书」，空附魔书可换 5 种锋利附魔书 + 水下呼吸 I / 水下速掘 I，8 个原质 + 铁块合成铁砧，8 种怪物掉落 + 剑合成抢夺 I 附魔书，八种珍馐 + 原质合成「秘制面包」（15 饥饿/15 饱和，吃下永久 +4 颗心，仅一次）。运行环境实测通过（掉落、合成、配方书解锁、调试函数），无自动化测试。

---

## 1. 运行环境

| 项 | 值 |
|---|---|
| 目标版本 | Minecraft Java **26.3**（2026-09-15 正式版，Wilderness Bound） |
| 数据包格式 | **121.0**；资源包格式 97.1 |
| Java | SE 25 |
| 启动器实例 | HMCL 版本隔离，gameDir = `~/.config/hmcl/.minecraft/versions/26.3-NeoForge/` |
| 世界 | `saves/新的世界/` |
| 模组环境 | NeoForge **26.3.0.118**（FML 12.0.17）；JEI 31.14.0.72、Terralith、Sodium 等约 20 个；另有 `RecipesLibrary-26.1-4.0.2`（**本包不依赖它**，见 §7.7） |
| 数据包安装位置 | `saves/新的世界/datapacks/magic-datapack.zip`（sha256 `0ee8aae8…0d14`，与仓库内 zip 一致） |
| 世界资源包 | **未安装**（`resources.zip` 已删除，见 §7.6） |

---

## 2. 仓库结构

```
mcmod/
├── magic-datapack/            # 数据包源目录（由脚本生成，勿手改）
├── magic-datapack.zip         # 成品（74 个文件）
├── magic-resourcepack/        # 显示兜底资源包源（当前未安装）
├── magic-resourcepack.zip
├── tools/
│   ├── fetch_vanilla.py       # 下载 26.3 官方服务端 jar，解出原版数据到 .work/data
│   ├── build_pack.py          # 生成数据包 + zip（唯一需要改的文件）
│   └── build_resourcepack.py  # 生成资源包 + zip
└── .work/                     # 原版数据 + 反编译工作区（约 215 MB，可删）
    ├── data/                  # 26.3 原版 loot_table / recipe / tags（构建输入）
    ├── server.jar, client.jar # 官方 jar（可删，脚本会重新下载）
    └── server_inner/          # 反编译用类文件（可删）
```

`magic-datapack/` 里除 `pack.mcmeta`、`data/magic/**` 外，其余全是脚本从 `.work/data` 复制生成的，**不要在生成目录里手改**。

---

## 3. 数据包内容（74 个文件）

| 路径 | 数量 | 内容 |
|---|---|---|
| `pack.mcmeta` | 1 | `min_format`/`max_format` 均为 `[121,0]`，description「魔法原质」 |
| `data/minecraft/loot_table/entities/*.json` | 44 | 26.3 原版表的**完整拷贝** + 追加一个原质池（42 敌对 + 2 Boss） |
| `data/magic/loot_table/debug/essence.json` | 1 | 调试发放：9 个原质（`/loot give` 用） |
| `data/magic/recipe/*.json` | 11 | 1 空附魔书 + 5 锋利 + 水下呼吸 + 水下速掘 + 铁砧 + 抢夺 + 秘制面包 |
| `data/magic/function/debug/*.mcfunction` | 4 | `on` / `off` / `give` / `secret_bread` |
| `data/magic/function/secret_bread/bonus.mcfunction` | 1 | 吃掉秘制面包后设置最大生命值 |
| `data/magic/advancement/*.json` | 12 | 11 条配方解锁 + 1 条「吃掉秘制面包」 |

命名空间：`magic`。包内**没有** README/说明文件（按需求）。

---

## 4. 物品定义

三个「自定义物品」（魔法原质、空的附魔书、秘制面包）都是原版物品 + 组件（纯数据包无法新增物品 ID）。

### 4.1 魔法原质

- 基底：`minecraft:command_block_minecart`（生存不可获得、非方块、可正常破坏方块、右键只对铁轨有反应）
- 组件：`item_name`「魔法原质」(light_purple)、`lore`、`custom_data{magic:essence:1}`、`max_stack_size:64`、`item_model:minecraft:amethyst_shard`、`enchantment_glint_override:true`、`rarity:rare`

### 4.2 空的附魔书

- 基底：`minecraft:enchanted_book`，**不写 `stored_enchantments`**（这就是「空」）
- 组件：`item_name`「空的附魔书」(light_purple)、`lore`、`custom_data{magic:blank_book:1}`、`enchantment_glint_override:true`
- 副作用（有意）：无法在铁砧合书/给物品附魔

### 4.3 秘制面包

- 基底：`minecraft:bread`（贴图天然就是面包，`item_model` 再显式写一遍）
- 组件：`item_name`「秘制面包」(gold)、`lore`、`custom_data{magic:secret_bread:1}`、`food{nutrition:15, saturation:15.0, can_always_eat:false}`、`enchantment_glint_override:true`、`item_model:minecraft:bread`、`rarity:epic`
- **`food.saturation` 是实际饱和度点数**（26.3 的 `FoodData.eat(FoodProperties)` 直接 `add(nutrition, saturation)`，`Builder` 才在构建时算 `nutrition×modifier×2`），所以写 `15.0` 而不是 `0.5`；饱和度和饥饿值都会被 `FoodData.add` 截到当前饥饿值（上限 20）。
- 吃下后（只算第一次）：`attribute @s minecraft:max_health base set 28`，由 `magic:secret_bread` advancement（`consume_item` 触发、按 `custom_data` 精确匹配）的 `rewards.function` 执行；`base` 而不是 `modifier` 的原因见 §7.10。
- 副作用：仍是 `minecraft:bread`，村民会当食物收、能堆肥；并且能顶替配方里的「面包」格（见 §7.11）。

---

## 5. 掉落规则

| 情况 | 概率 | 数量 |
|---|---|---|
| 普通敌对生物（仅玩家击杀） | 20% | 1–3 个（均匀随机） |
| 抢夺 I / II / III | 25% / 30% / 35% | 同上 |
| 凋灵、末影龙 | 100% | 8 个 |
| 调试开关 `magic_debug=1` | 100% | 1–3 个 |

判定细节：

- 仅玩家击杀（`killed_by_player`）；玩家射出的箭/三叉戟算，宠物与陷阱不算。
- 掉落物生成在尸体位置，受抢夺附魔影响（`random_chance_with_enchanted_bonus`，`unenchanted 0.20`，`linear base 0.25 / +0.05 每级`）。
- 42 只敌对生物清单（定义在 `build_pack.py` 的 `HOSTILE`）：
  blaze, bogged, breeze, camel_husk, cave_spider, creaking, creeper, drowned, elder_guardian, enderman, endermite, evoker, ghast, giant, guardian, hoglin, husk, illusioner, magma_cube, parched, phantom, piglin, piglin_brute, pillager, ravager, shulker, silverfish, skeleton, slime, spider, stray, sulfur_cube, vex, vindicator, warden, witch, wither_skeleton, zoglin, zombie, zombie_nautilus, zombie_villager, zombified_piglin
- Boss：`wither`、`ender_dragon`（`BOSS`）。
- 未包含：中立/被动生物（村民、铁傀儡、雪傀儡、猪、骆驼、铜傀儡等），以及 `skeleton_horse`、`zombie_horse` 这类不主动攻击的。

实现方式：**逐张覆盖原版实体战利品表**（Java 没有全局掉落修饰器），每张表 = 原版内容逐字节保留 + 末尾追加池。追加池条件：

```json
{"type":"minecraft:any_of","terms":[
  {"type":"minecraft:all_of","terms":[
    {"type":"minecraft:killed_by_player"},
    {"type":"minecraft:random_chance_with_enchanted_bonus",
     "enchantment":"minecraft:looting","unenchanted_chance":0.20,
     "enchanted_chance":{"type":"minecraft:linear","base":0.25,"per_level_above_first":0.05}}]},
  {"type":"minecraft:entity_scores","entity":"attacking_player","scores":{"magic_debug":1}}
]}
```

---

## 6. 配方（11 条，全部 `crafting_shaped`）

| 配方 ID | 布局 | 产物 |
|---|---|---|
| `magic:blank_enchanted_book` | 中心书 `minecraft:book`，八格魔法原质 | 空的附魔书 |
| `magic:sharpness_book_1` | 中心空附魔书，八格铜剑 | 锋利 I |
| `magic:sharpness_book_2` | 八格铁剑 | 锋利 II |
| `magic:sharpness_book_3` | 八格金剑 | 锋利 III |
| `magic:sharpness_book_4` | 八格钻石剑 | 锋利 IV |
| `magic:sharpness_book_5` | 八格下界合金剑 | 锋利 V |
| `magic:respiration_book` | 中心空附魔书；上=任意鱼、左=墨囊、右=海带、下=玻璃瓶 | 水下呼吸 I |
| `magic:aqua_affinity_book` | 同上但下=任意镐 | 水下速掘 I |
| `magic:anvil` | 中心铁块，八格魔法原质 | 铁砧 ×1 |
| `magic:looting_book` | 中心空附魔书；上=火药/骨头/箭，中=线/·/蜘蛛眼，下=腐肉/幻翼膜/任意剑 | 抢夺 I |
| `magic:secret_bread` | 中心魔法原质；上=金苹果/金胡萝卜/牛排，中=熟羊肉/·/熟猪排，下=任意鱼/面包/谜之炖菜 | 秘制面包 |

布局示意（后两条）：`[" F ", "IBK", " P "]` / `[" F ", "IBK", " G "]`；铁砧：`["EEE", "EIE", "EEE"]`（I=铁块）；抢夺：`["PBA", "TKE", "FMW"]`；秘制面包：`["PCS", "MEO", "FBW"]`。

关键点：

- **自定义材料用 `neoforge:components` ingredient 精确匹配组件**（见 §7.7），所以：
  - 裸 `command_block_minecart` 不能当魔法原质；
  - 真正的附魔书不能顶替空的附魔书；
  - 配方书/JEI 显示的是带组件的真实物品（名字、lore、光效都对）。
- 标签：鱼 = `#minecraft:fishes`（**含熟鱼**），镐 = `#minecraft:pickaxes`（含铜镐），剑 = `#minecraft:swords`（含铜剑/木剑）。
- 产物：锋利/水下书只写 `stored_enchantments`，是标准原版附魔书（铁砧可用）；空附魔书带自定义名与 `custom_data`。

---

## 7. 关键决定与踩过的坑（按时间顺序，接手的重点）

### 7.1 26.3 的战利品表语法与旧版本完全不同

26.3 起：`functions` → `modifier`、`conditions` → 单数 `condition`、修饰器里的 `function` → `type`；`random_chance_with_looting` 被删除，替代品是 `random_chance_with_enchanted_bonus`（`enchantment` + `unenchanted_chance` + `enchanted_chance` 等级曲线）。
**网上 1.20/1.21 的教程写法在这里全部失效。** 新增内容一律从 `.work/data` 里的原版表抄结构。

### 7.2 Java 版没有「全局掉落修饰器」

想给所有敌对生物加掉落，只能逐表覆盖；覆盖是**整文件替换**（tag 文件才合并）。因此 44 张表都是 26.3 原版内容的完整拷贝——这是版本锁死的根源。

### 7.3 `pack.mcmeta` 必须用 `min_format` / `max_format`

1.21.9 起 `supported_formats` 被移除，`pack_format` 变成可选。当前写法：

```json
{"pack":{"description":"魔法原质","min_format":[121,0],"max_format":[121,0]}}
```

### 7.4 函数必须是 `.mcfunction`

第一版把函数写成 `function/debug/on.json`，游戏报「未知的函数 magic:debug/on」。数据包里只有战利品表/配方/进度是 JSON，函数是纯文本 `.mcfunction`。

### 7.5 基底不能用调试棒

第一版基底是 `minecraft:debug_stick`，结果**拿着魔法原质无法破坏方块**。原因：26.3 `DebugStickItem.canDestroyBlock(...)` 硬编码 `return false`（整个 26.3 只有它覆盖了这个方法）。
换成 `minecraft:command_block_minecart`：生存拿不到、不是方块物品、能正常挖方块；唯一残留是**对着铁轨右键会生成一辆命令方块矿车并消耗 1 个**（`MinecartItem` 只认 `#minecraft:rails`）。

### 7.6 显示问题：资源包方案已废弃

配方的 ingredient 只存物品 ID，所以 JEI/配方书最初显示的是基底物品（矿车）。曾用资源包按 ID 全局改名解决，但副作用是 `/give @s minecraft:command_block_minecart` 也显示成「魔法原质」（用户报过这个问题）。
**现已改用 `neoforge:components`（§7.7），显示由 ingredient 自己的 `display()` 提供，资源包已从世界删除。**
`magic-resourcepack.zip` 保留在仓库里作为兜底：如果 JEI 显示退回基底名，把它复制成 `saves/新的世界/resources.zip` 并重进世界。

### 7.7 组件匹配：靠 NeoForge，不靠模组

26.3 的 vanilla `Ingredient.CODEC` 只是 `HolderSet<Item>`，装不下组件。但 NeoForge 26.3 把 `Ingredient` 打成了分发式 codec（`IngredientCodecs`，dispatch 键 `neoforge:ingredient_type`），自带 `neoforge:components`（`DataComponentIngredient`）。
它的 `display()` 返回带完整组件的 `ItemStackTemplate`，所以配方书和 JEI（31.x 有 `SlotDisplay` 解释器）都会显示真实物品。
**`Recipes Library` 模组提供同类能力（`recipes_lib:components`），本包没有使用，删掉它不影响。**

### 7.8 配方书解锁靠 advancement

26.3 配方书只渲染服务端下发的「已解锁」配方；原版解锁来自 advancement 的 `rewards.recipes`，不是捡到材料自动解锁。所以每条配方配一个 advancement（`inventory_changed` + `recipe_unlocked` 二选一 + `rewards.recipes`）：

| advancement | 触发物品 |
|---|---|
| `unlock_blank_enchanted_book` | 魔法原质 |
| `unlock_sharpness_book_1..5` | 铜/铁/金/钻石/下界合金剑 |
| `unlock_respiration_book` | `#minecraft:fishes` |
| `unlock_aqua_affinity_book` | `#minecraft:pickaxes` |
| `unlock_anvil` | 铁块 |
| `unlock_looting_book` | 火药 |
| `unlock_secret_bread` | 金苹果 |

判定看整个背包，所以已经拥有的物品会在下一次背包变化时触发。想重测渐进解锁：`/recipe take @s *`。

### 7.9 26.3 食物组件的 `saturation` 是绝对值

反编译核对：`FoodProperties` 是 `record(nutrition, saturation, canAlwaysEat)`，`FoodData.eat(FoodProperties)` → `add(nutrition, saturation)`，而 `Builder` 在 `build()` 时才做 `FoodConstants.saturationByModifier(nutrition, modifier) = nutrition × modifier × 2`。所以数据里写组件时填的是**最终饱和度点数**（旧教程里的倍率写法会让饱和度只有零点几）。

### 7.10 「永久 +最大生命值」只能靠 advancement + 函数 + 属性

物品组件不能改玩家的属性，食物组件只能挂状态效果。做法：`consume_item` advancement → `rewards.function` → `/attribute`。

- **必须用 `base set`，不能用 `modifier add`**：`ServerPlayer.restoreFrom(old, false)`（死亡重生）只 `assignBaseValues`，不复制 permanent modifiers，用 modifier 的加成死亡后就没了；base 会被复制，`setHealth(getMaxHealth())` 之后就是新的上限。
- advancement 只能完成一次 → 正好满足「只加一次」。若以后要「每个都叠加」，得在 reward function 里 `advancement revoke` 自己（并改用记分板累计，否则 base set 会覆盖）。
- 权限：advancement 的 reward function 以 `GAMEMASTER`（2 级）执行（`AdvancementRewards.grant`），`/attribute` 需要 2 级，没问题。
- 现在写死 `base set 28`（默认 20 + 8）；如果以后有别的加生命上限的东西，要改成读当前 base 再加 8（宏函数）。
- 上限：`max_health` 取值 1–1024，且属性挂在玩家身上、和物品无关，丢物品不会掉心。

### 7.11 秘制面包能顶替配方里的「面包」格

配方材料按「物品 ID + 列出的组件」匹配：`"B": "minecraft:bread"` 只看 ID，所以秘制面包自己也符合这一格（它本质仍是 bread，只是多了 `item_name`/`food`/`custom_data` 等组件）。结果就是可以拿一个秘制面包当面包材料再做一个，净亏另外 7 种食物，不是复制漏洞。
无法用数据包排除：`DataComponentExactPredicate`（`neoforge:components` 用的也是同类语义）只能要求「某组件存在且值相等」，不能要求「某组件不存在」。想堵死只能换材料。

---

## 8. 构建与安装

```bash
cd /home/Endxcher/project/mcmod

# 首次 / 升级 MC 版本时：拉 26.3 官方数据（约 60MB 下载，解到 .work/data）
python3 tools/fetch_vanilla.py

# 生成 magic-datapack/ 与 magic-datapack.zip
python3 tools/build_pack.py

# 装进世界（路径按实际世界名）
cp magic-datapack.zip "/home/Endxcher/.config/hmcl/.minecraft/versions/26.3-NeoForge/saves/新的世界/datapacks/magic-datapack.zip"
```

游戏内 `/reload`（世界资源包变更才需要退到标题界面重进）。

**升级 Minecraft 版本时**：改 `fetch_vanilla.py` 里的 `VERSION`、`pack.mcmeta` 的格式号，重跑两个脚本；若战利品表语法再变，需要重新核对 §7.1 的字段名。

---

## 9. 常用调试命令

```
/function magic:debug/give         # 9 个魔法原质 + 1 本书
/function magic:debug/secret_bread # 9 个原质 + 秘制面包配方的其余 8 种材料
/function magic:debug/on           # 之后玩家击杀必掉 1–3 个
/function magic:debug/off          # 关闭
/loot give @s loot magic:debug/essence   # 只发 9 个原质
```

重测秘制面包的一次性加成（吃完再加就无效了），先撤销再重置上限：

```
/advancement revoke @s only magic:secret_bread
/attribute @s minecraft:max_health base reset
```

手写 `/give`（组件必须带全，否则配方不认）：

```
/give @s minecraft:command_block_minecart[minecraft:item_name={text:"魔法原质",color:"light_purple"},minecraft:lore=[{text:"凝聚的原始魔力",color:"gray",italic:false}],minecraft:custom_data={"magic:essence":1},minecraft:max_stack_size=64,minecraft:item_model="minecraft:amethyst_shard",minecraft:enchantment_glint_override=true,minecraft:rarity="rare"] 64

/give @s minecraft:enchanted_book[minecraft:item_name={text:"空的附魔书",color:"light_purple"},minecraft:lore=[{text:"尚未铭刻任何附魔",color:"dark_gray",italic:false}],minecraft:custom_data={"magic:blank_book":1},minecraft:enchantment_glint_override=true]

/give @s minecraft:enchanted_book[minecraft:stored_enchantments={"minecraft:sharpness":5}]
/give @s minecraft:enchanted_book[minecraft:stored_enchantments={"minecraft:respiration":1}]
/give @s minecraft:enchanted_book[minecraft:stored_enchantments={"minecraft:aqua_affinity":1}]
```

---

## 10. 验证状态

已实测通过：掉落（含 debug 强制掉落）、空附魔书合成、锋利书配方、`debug/give`、配方书解锁、`/give` 带组件发放。
新增的铁砧配方（`magic:anvil`）、抢夺 I 配方（`magic:looting_book`）和秘制面包（`magic:secret_bread`）已构建并安装，**尚未进游戏实测**：`/reload` 后应能分别用「8 原质 + 铁块」「8 种怪物掉落 + 空附魔书」「8 种珍馐 + 原质」在工作台合成；吃掉秘制面包后最大生命应变成 14 颗心（20 → 28 HP），且死亡重生后仍是 14 颗心。

**待确认**：JEI 里材料是否显示为「魔法原质 / 空的附魔书」本体（依赖 §7.7 的 `display()`；如果仍显示基底名，按 §7.6 装回兜底资源包）。

没有自动化测试；所有验证都在游戏内手动完成。

---

## 11. 已知限制 / 待办

1. **版本锁死 26.3**：44 张表是原版拷贝，换版本必须重建。
2. **与其它改同一张实体战利品表的包/模组冲突**（当前实例没有这类模组）。
3. 空附魔书不能在铁砧合并/附魔（设计如此）。
4. 魔法原质对着铁轨右键会生成命令方块矿车并消耗 1 个（基底固有行为）。
5. 拿裸基底物品（`/give` 不带组件）不能参与配方（有意）。
6. 兜底资源包 `magic-resourcepack.zip` 若启用，会让 `/give` 的裸基底也显示成「魔法原质」。
7. `.work/` 约 215 MB（server.jar / client.jar / server_inner），确认不再需要反编译后可以整个删掉，`fetch_vanilla.py` 会重建数据。
8. 秘制面包仍是 `minecraft:bread`：村民会吃、能堆肥、能顶替配方里的面包格（§7.11）。
9. 秘制面包的 +4 心写死 `base set 28`；以后若有别的加生命上限的内容，需要改成读当前 base 再 +8。
10. 若以后要加怪/加配方：改 `build_pack.py` 的 `HOSTILE` / `BOSS` / `SHARPNESS_RECIPES` / `AQUATIC_RECIPES` / `SECRET_BREAD*` / `UNLOCK_RULES` 后重跑脚本，不要手改生成目录。

---

## 12. 需求时间线

1. 初始需求：击杀敌对生物掉落魔法原质；书 + 8 原质 → 空附魔书（26.3）。
2. 掉率 10% → 20%；抢夺 +2%/级 → +5%/级；数量 1–3；Boss 8 个。
3. 新增 5 条锋利配方（铜/铁/金/钻石/下界合金剑）。
4. 新增水下呼吸 I、水下速掘 I 配方。
5. 修复：函数后缀（`.mcfunction`）、基底不能挖方块（换 command_block_minecart）、JEI/配方书显示（资源包 → 组件 display）。
6. 配方解锁改为渐进（拿到对应材料才解锁）。
7. 改用 `neoforge:components` 精确匹配并移除资源包。
8. 新增铁砧配方：中间铁块、八格魔法原质 → 铁砧（解锁触发=铁块）。
9. 新增抢夺 I 配方：火药/骨头/箭/线/蜘蛛眼/腐肉/幻翼膜/任意剑围住空附魔书 → 抢夺 I 附魔书（解锁触发=火药）。
10. 新增秘制面包：八种珍馐围住魔法原质 → 面包基底的自定义食物（15 饥饿/15 饱和/发光），吃下第一次永久 +4 颗心（解锁触发=金苹果）。
