# AI slop 模式清单与对照改法

"看起来能跑但很脏"的代码有固定形状。本文件给判别信号和改法，用来替代"凭感觉简化"。
每一条都写明**什么时候算 slop、什么时候必须保留**——照单全删是另一种 slop。

## 1. 六类 slop

| 类别 | 判别信号 | 默认级别 |
|---|---|---|
| **重复** | 同一段逻辑出现 2 次以上；同一校验写两遍；两个几乎相同的分支 | L2 |
| **死代码** | 零调用、不可达、恒真/恒假的旗标、调试残留 | L1（动态引用 → L3） |
| **无意义抽象** | 只转发一次的包装、单实现接口、为一次性需求写的通用工具、过度泛型 | L2 |
| **边界越层** | 路由层直接拼 SQL、组件里直连数据库、领域层 import UI、工具层读全局配置 | L2/L3 |
| **缺测试** | 被清理的行为没有任何断言；改动区域零覆盖 | 先补最窄回归测试 |

## 2. 对照改法（正例均为"行为不变"）

### 2.1 防御过度的 try/catch

```ts
// slop：catch 里只是原样抛出，没有任何补偿动作
try { return await load(id); } catch (e) { throw e; }

// 改：去掉这层无信息的 try，让错误自然上抛
return await load(id);
```

```ts
// 不是 L1：吞掉异常改变了对外行为（原本报错的地方变成静默成功）
try { await save(x); } catch { /* ignore */ }

// 处理：标 L3。先查 git log / 调用方，确认是要降级、重试还是本该报错；不确认不动
```

保留条件：catch 里有补偿动作（重试、回滚、降级、指标），或框架要求必须捕获。
注意：删掉 try 会让堆栈起点上移一层，debug 体验略变；项目对堆栈有硬要求时按 L2 处理。

### 2.2 薄包装 / 透传层

```ts
// slop：只改名转发，没有默认值、校验、日志、类型收窄
const fetchUser = (id: string) => api.getUser(id);

// 改：只删调用点这一层，直接用 api.getUser(id)
```

保留条件：包装里有缓存、重试、鉴权、错误转换、参数默认值，或它是稳定对外入口（对外契约 → L3）。

### 2.3 冗余断言 / 双保险

```ts
const id = (input as any as string)!;   // slop：类型已声明或已判空，断言只是噪音
const total = items?.length ?? 0;        // slop：items 已被类型/校验保证是数组，?. 与 ?? 永不生效
```

改：删掉多余 cast 与非空断言，让类型系统说话；如果删了编译不过，说明它并非冗余。

**反例警告**：`find(...) ?? null` 不是冗余。`Array.prototype.find` 只返回 `T | undefined`，
换成 `null` 会改变 `=== null` 判断、JSON 序列化（`undefined` 丢键、`null` 留键）和默认参数语义——
这属于行为变更，只能标 L3。

### 2.4 嵌套三元 / 一行流

```ts
// slop
const s = loading ? 'loading' : err ? 'error' : done ? 'done' : 'idle';
const total = rows.filter(r => r.ok).map(r => r.amount).reduce((a, b) => a + b, 0);

// 改：多分支用 if/else 或 switch；链式拆成有名字的中间步骤
if (loading) return 'loading';
if (err) return 'error';
if (done) return 'done';
return 'idle';

const okRows = rows.filter(r => r.ok);
const amounts = okRows.map(r => r.amount);
const total = amounts.reduce((a, b) => a + b, 0);
```

保留条件：两分支的简单取值（`const label = ok ? '开' : '关'`）本来就清楚，不要为"拆开"而拆开。

### 2.5 过度泛型与一次性工具

```ts
// slop：只有一个调用方，却写成三段泛型 + 选项对象
function transform<T, U, K extends keyof U>(items: T[], opts: { map: (t: T) => U; key: K }): Record<string, U>

// 改：按唯一调用点特化，名字写清楚
function groupUsersByOrg(users: User[]): Record<string, User[]>
```

保留条件：确实有多调用方，或它来自公共库/需要对外复用（→ L3 契约）。

### 2.6 双份状态

```ts
// slop：fullName 与 first/last 各自维护，迟早不同步
const user = { first, last, fullName: `${first} ${last}` };

// 改：保留一个真源，另一个用派生函数
const fullName = (u: User) => `${u.first} ${u.last}`;
```

保留条件：派生成本高（大数据集/频繁渲染）且已有同步不变量与测试。

### 2.7 边界越层

```ts
// slop：HTTP 处理函数里写业务 SQL、组件里直连数据库
app.get('/orders', async (req, res) => { res.json(await db.query('select * ...')) });

// 改：下沉到已有仓库层/服务层调用，路由只做解析与序列化
app.get('/orders', async (req, res) => { res.json(await orders.listFor(req.user)); });
```

边界越层通常不是"删代码"能手改的：先标 L2，确认目标层已存在同类函数后再搬；没有就**不要**就地新建抽象。

### 2.8 调试残留与死旗标

```ts
console.log('here', payload);            // 删（项目有统一日志时）
if (FEATURE_NEW_CHECKOUT) { ... }        // 旗标恒真且已全量 → 拆掉分支（L2），配置入口改动属 L3
```

## 3. 注释层的"AI 味"

| 味道 | 反例 | 改法 |
|---|---|---|
| 过程旁白 | `// Step 1: 校验` `// 修复了刚才的问题` | 删 |
| 负面/前态表述 | `// 不删旧的 X，改成 Y` `// 这里不是 Z` | 直接说当前行为 |
| 多从句堆叠 | 一句话解释三件事 | 一句一个意思，拆开 |
| 空泛术语 | 门禁/兜底/承重/落地/拉齐/沉淀 | 换成具体动作：检查/处理某种情况/必要/实现/统一/记录 |
| 未说明返回形状 | `// 返回结果` | 逐个说明字段或分支含义 |
| 复述签名 | `// 参数 id：用户 ID` | 只有约束（格式/来源/可信度）才写 |

术语降噪不是黑名单：领域精确术语要保留（如 `opaque`、`TOCTOU`、`idempotency key`、`FHIR`），
换成"通用"反而丢掉契约。

## 4. 使用方式

- 全仓模式：把命中的模式写进台账"问题类型"列，按类别分批，不按文件分批。
- 局部模式：先按本清单扫一遍目标范围，再决定是删、是合并、还是只记录。
- 每条改动都要能回答两个问题：**删了谁会坏？改完行为怎么证明没变？** 答不上来就是 L3。
