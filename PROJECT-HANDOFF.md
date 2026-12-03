# PUSHUP · 项目交接活文档（给接手的 AI / 开发者）

> **这是本项目的唯一权威说明。** 换 AI 接手、改功能、修 bug 之前，先读完这份再动手。
> 最后更新：**2026-12-03**，对应发布版本 **v1.53**（代码+发布均在 PUSHUP/main）。
>
> 旧的 v1.30 时代误导文档（`HANDOFF.md`、`HANDOFF-PROMPT.md`、`supabase.sql`、`supabase-proxy/`）
> 已于 2026-11-25 **清理删除**（还写着 Supabase 反代、Lite 版、4 个 tab，容易误导）。
> 本项目早已不用 Supabase / 云函数反代，后端是 MySQL（见第 7 节）。`README.md` 是门面介绍，本文是唯一权威活文档。

---

## 1. 三十秒速览

| 项 | 内容 |
|---|---|
| 是什么 | 极简俯卧撑训练记录 Android App，主体是**单文件 Web App `index.html`**，用 Capacitor 包成 APK |
| 技术栈 | 原生 HTML/CSS/JS（无框架、无构建步骤）+ Capacitor + MySQL 8.0 后端（PHP 单文件 `api.php`）+ localStorage 本地兜底 |
| 代码仓库 | **`simplejuzi/PUSHUP` 的 `main` 分支**（2026-11-25 迁移完成，代码与发布统一到这一个仓库） |
| 发布仓库 | 同上 `simplejuzi/PUSHUP`，Release 发这里，App 检查更新也读这里的 `releases/latest` |
| 旧仓库 | `simplejuzi/pushup-lite` 已设为**私有只读存档**，不再使用；原主线 `transition/legacy-upgrade` 的内容已迁到 PUSHUP/main |
| 包名 / 签名 | `com.simplejuzi.pushup` / 调试密钥 `signing/debug.keystore`（指纹 `5E:9C:…:55:56`），可覆盖安装 |
| 当前发布 | **v1.53**，versionCode `10024`，Service Worker 缓存 `pushup-transition-v25` |
| 页面 | **5 个 tab**：记录 · 数据 · 历史 · 动态 · 我的（外加排行榜/消息/个人主页/动作库等二级页） |
| 云端 | MySQL 8.0，接口 `http://154.12.36.171:27080/pushup/api.php`（宝塔服务器，见第 7 节） |

---

## 2. 技术栈与架构

- **前端**：一个 `index.html` 装下全部 HTML/CSS/JS（约 8000 行）。没有 React/Vue、没有 npm 打包，`<style>` 分块 + `<script>` 分块组织，新功能通常以「追加一个 `<style id="...">` / `<script id="...">`」的方式叠加，避免改动老代码。
- **壳**：Capacitor（`capacitor.config.json`、`package.json`、`tools/build-apk.py`），`webDir` 是 `www`，构建时把 `index.html` 等拷进去。开了明文流量（`cleartext: true`、`allowMixedContent: true`），因为后端是 http 非标端口。
- **后端**：`mysql/api.php` 单文件 PHP（PDO），兼容原 Supabase 风格的 `api.php?path=...` 路由。表结构在 `mysql/schema.sql`。无第三方依赖。
- **数据策略**：**本地优先 + 云端同步**。localStorage 存全量（`sLoad()`/`sSave()`），登录后 `syncCloud()` 把云端 posts/likes/comments/records/settings 拉下来合并；离线也能完整用，联网才同步。
- **通知/提醒**：纯本地计算（`v141-notif-js` 脚本块），读已同步下来的点赞/评论，不额外发请求。已读线存 localStorage `pushup_notif_seen_v1`。

---


## v1.48 本轮改动（2026-12-03）
> 参考 ScreenBench UI 库的一次批量体验升级，全部落在 `index.html` 末尾独立的 `<style id="v148-style">` + `<script id="v148-js">` 块，尽量包装原函数而不改老逻辑。

**页面功能**
- 记录页「今日目标」：`#goalCard` 内新增圆环 SVG（`#goalRingFill`/`#goalRingPct`），周长 `C=2π×34≈213.6`；包装 `renderGoal()` 同步进度与百分比数字滚动。
- 数据页空态：`renderStats()` 无训练量时渲染 `.data-empty`（浮动插画 + 引导文案 + 「去记录第一组」按钮）。
- 动态页顶部：原来 4 个按钮 → 消息 / 更多(`#feedMoreBtn`) / 发动态；排行榜、找朋友、我的动态收进 `.feed-menu`，`toggleFeedMenu()/closeFeedMenu()` 控制，点外部自动关。
- 数字逐位滚动：包装 `renderStats()` 后给 `#kpis .v`/`.stat3 .v` 套 `.odo` 逐字符入场。
- 图表视图：数据页加 `#chartSwitch`（柱状图/热力图），`drawHeat()` 画近 12 周 84 格热力（补周一前置空格），`pickHeatDay()` 点了跳历史页。
- 动态自动加载：删掉「展开看看」按钮，改 `feedLoadMore()`（每次 +10）+ `bindFeedAutoLoad()` 监听 `.feed-scroll` 滚动到底 180px 触发，带 loading 与到底提示。

**仪式感动效**
- 保存记录：包装 `toast()`，命中保存类文案弹 `.save-check` 打勾回弹。
- 彩蛋：`#eggModal` 蛋晃动→裂开→光扫；稀有/传说加 `.rare` 金色光。
- 周报：`openWeekReport()` 后给图片容器加 `.week-receipt` 小票锯齿 + 撕纸入场。
- 成就徽章：`badgeFx()` 翻牌 + 5 颗粒子飞散。
- 同步状态：包装 `syncCloud()`，`syncPill()` 顶部胶囊「同步中…→已同步 ✓／离线」。
- 桌面底栏：`bindDock()` 鼠标靠近时相邻 tab 轻微放大（仅 ≥700px + pointer:fine）。

**兜底经验（重要）**：无头 Chrome 的 rAF / CSS transition 不推进，圆环 `strokeDashoffset`、百分比数字、`.odo` 数字会停在初值（0% / 不可见）。全部加了 `setTimeout` 落定兜底（圆环 1.2s、百分比 1s、odo 1.4s）。以后写数字/圆环动效都要带兜底。

**已修的小问题**：点赞列表去掉头像只留文字且 0 赞时固定占位；「动态 N」与编辑按钮垂直居中；点赞数字固定 13px 不跳；爱心只跳被点的那个；动作数量/体重/臂围大数字输入聚焦时不再有丑陋高亮框（全局 `input:focus` 已收窄到有边框的输入框）。

## v1.49 本轮改动（2026-12-03，已发布）
> 需求：用户反馈「顶上弹出的提示会被前置摄像头挖坑挡住」。根因：v1.48 的 `.sync-pill`（同步中…／已同步 ✓）是 `position:fixed;left:50%;top:14px`，而 v1.45 起 `StatusBar.overlaysWebView=true` + 透明状态栏让 WebView 铺到状态栏下方；**Android WebView 在这个模式下 `env(safe-area-inset-top)` 常返回 0**，原来那套 safe-area 留白全部失效。

- **原生**：`native/PUSHUPBridge.java` 新增 `@PluginMethod getSafeTop()`，读 `WindowInsets.getSystemWindowInsetTop()` 与 `DisplayCutout.getSafeInsetTop()` 取较大值，转 dp 返回 `{value, px}`；两级兜底（`status_bar_height` 系统资源 → 24dp），`decorView.post()` 补偿首次未 attach。`.github/workflows/build-apk.yml` 的 styles.xml 注入加 `android:windowLayoutInDisplayCutoutMode=shortEdges`（竖屏明确允许内容延伸到挖孔区、由网页避让），并把注入改成「按项独立判断」，避免模板已含 `statusBarColor` 时整段被跳过。
- **网页**：`index.html` 的 `:root` 新增 `--safe-top:env(safe-area-inset-top, 0px)`；全文 12 处 `env(safe-area-inset-top)` 统一换成 `var(--safe-top,0px)`（`.screen` 顶部留白、`.splash .brand`、`.iv-count`、`.pd-top/.ch-top`、`body.feed-lock .screen` 等）；`.sync-pill` 的 `top:14px` 改成 `calc(14px + var(--safe-top,0px))`。末尾新增 `<style id="v149-safe-top">`：二级页头部从固定 `height` 改成 `min-height + padding-top`，防止注入安全高度后被 `box-sizing` 吃掉、把标题和返回键压扁。
- **注入链路**：末尾 `<script id="v149-safe-top-js">` —— **只在本机原生环境（Capacitor）生效**：先写 `--safe-top:26px` 保底（插件异步返回前就不会压到挖孔），再调 `PUSHUPBridge.getSafeTop()` 覆盖真实 dp（钳制 20~90px），0/300/1200ms 重试 + `resize`/`orientationchange`/`visibilitychange` 重取；浏览器 / PWA 保持 `env()` 原行为。对外留 `window.__setSafeTop(px)` 方便预览调试。
- **验证**：6 个 script 块 `node --check` 全过；workflow 5 段 Python `ast.parse` 全过；`javac -encoding UTF-8` 无语法错误（只缺 Android SDK 依赖，预期）；无头 Chrome 实测 —— 浏览器环境胶囊 `top=14px` / 页面 `padding-top=4px`（与改前一致），模拟原生 34dp 时胶囊 `top=48px` / 页面 `38px` / `.pd-top` `min-height=84px` / `--safe-top=34px`。
- **发布结果**：PUSHUP/main commit `e10fc1d8`（代码）＋ docs commit，构建 run `46969138382` 成功，Release id `466887132`，`releases/latest` 指向 v1.49。APK `PUSHUP-v1.49.apk` 4,165,301 字节，sha256 `9f1518f5…2ecd2`，签名 `5E:9C:…:55:56`，可覆盖安装。版本 5 处已同步（APP_VERSION / APP_CHANGELOG 3 条 / version.json / sw.js v21 / versionCode 10020）。
- 历史坑（本次未动）：`index.html` 第 900 行 `.ch-top{...}` 缺选择器起始，那段是无效 CSS；聊天页头部样式实际由 v145 的 `.pd-top,.ch-top` 提供。以后改聊天页头部要先补齐这一行。

## v1.50 本轮改动（2026-12-03，已发布）
> 需求：用户「更换了个头像，不显示」。排查确认**服务器完全正常**：云端 `profiles.avatar` 已存 `uploads/202612/d5d2…jpg`，图片直连返回 200 image/jpeg（11,140 字节，Nginx 静态缓存规则已生效），新版 `api.php` 的 `/upload` 路由与 `avatar` 列也都在。问题在 App 端 v1.11 留下的老逻辑。

**根因**
- `applyAccountProfile()`（登录 / 恢复会话 / 打开编辑资料都会跑）里有一句 `me.avatar=""`，注释还写着「Lite 版头像就是 emoji，不再有图片」，v1.47 加图片头像时漏改。
- `pullMyProfile()` 是「先从云端正确读到 avatar → 再被 applyAccountProfile 清空」，所以刚换的头像一刷新就没。

**改动（全在 index.html）**
- `applyAccountProfile(name,emoji,force,avatarPath)` 加第 4 参：传云端路径就用云端值，没传就保留本机；avatar 变化也参与 `changed` 判断，保证重渲染。
- `pullMyProfile()` 改为把 `p.avatar` 直接传给 `applyAccountProfile`，去掉原来那次重复写入。
- `saveProfileEdit()` 没选新照片的分支用 `keepAv` 把已有图片路径传进 `doProfileSave`（原来 3 处 `doProfileSave(nm,av)` 会清空头像）；顺手删掉一个两边相同的冗余三元。
- `sAv()` 图片加载失败时用 `sAvFallback(img)` 换成 emoji 文本，不再留空白头像位。
- **他人头像体检**：`pullFour()` 降级查询补 `avatar` 字段（原来 `select=id,name,emoji` 返回的行没有 avatar）；`syncCloud()` 新建他人用户时带上 `p.avatar`，且服务端没返回 avatar 字段时保留本机已同步值，不再误清。

**验证**
- 6 个 script 块 `node --check` 全过。
- 无头 Chrome 实测：登录后本机头像保留、云端路径正确覆盖、云端为空时清空、`<img src>` 拼成 `http://…/pushup/uploads/…`、只改名时头像保留、换回 emoji 时清空、加载失败回退 `<span>🐨</span>`。
- **发布结果**：PUSHUP/main 代码 commit `999e4adb` ＋ docs commit，构建 run `46976437646` 成功，Release id `466930013`，`releases/latest` 指向 v1.50。APK `PUSHUP-v1.50.apk` 4,165,855 字节，sha256 `eefa58db…20b1`，签名 `5E:9C:…:55:56`，可覆盖安装。版本 5 处已同步（APP_VERSION / APP_CHANGELOG 4 条 / version.json / sw.js v22 / versionCode 10021）。

## v1.51 本轮改动（2026-12-03，已发布）
> 用户反馈 v1.50 装了以后「头像还是一样没修复」。复核：服务器新旧两张头像图都 200 image/jpeg、无防盗链；云端 `profiles.avatar` 路径正确且用户又换过一次；`lite_bundle` 返回的 profiles 含 avatar；v1.50 APK 的 `assets/public/index.html` 里 `sAvFallback`/`applyAccountProfile(name,emoji,force,avatarPath)` 都在。**所以 v1.50 修的是「本机资料被清空」，没解决真机上「WebView 直接加载 http 图片」这一步。**

- **核心改动**：新增末尾独立脚本块 `<script id="v151-avatar-cache">`，实现 `avCacheGet/avCachePut`（localStorage `pushup_avatar_cache_v1`，最多 8 条）、`shrink`（Blob → 160px 正方形 jpeg dataURL）、`cacheAvatarBlob`（上传成功立刻缓存）、`warmAvatarCache`（云端头像后台补缓存 + 刷新界面）、`sAvRetry`（`<img>` 失败改用 fetch 取 blob → objectURL，再失败才回退 emoji）。
- `sAv()`：优先用本机缓存的小图；兼容 `data:image/` 头像；输出 `data-av-key`/`data-av-url` 供重试。`renderPeEmojiGrid()` 编辑资料预览也优先用缓存。
- `saveProfileEdit()` 上传成功分支、`pullMyProfile()`、`syncCloud()` 三处接上缓存逻辑（全部 typeof 防御、失败静默）。
- **追加需求（同批发布）**：用户反馈「不是老是弹出已同步，只有没网络的时候才弹出，已同步就不用弹了」。`v148-js` 里包在 `syncCloud()` 上的 `syncPill` 会在每次轮询同步时弹「同步中…→已同步 ✓」。改成：成功 / 进行中都不弹；`_isOffline()`（`NET_OK===false` 或 `navigator.onLine===false`）判定没网络时才弹一次「没网络，记录仍在本机」，`_offlinePillAt` 60 秒节流防轮询重复弹。全文 `syncPill(` 调用点从 3 处减到 1 处。
- **发布结果**：PUSHUP/main 代码 commit `2de593ab` ＋ docs commit，构建 run `47061814346` 成功，Release id `467412709`，`releases/latest` 指向 v1.51。APK `PUSHUP-v1.51.apk` 4,168,339 字节，sha256 `0317dd13…f65f65`，签名 `5E:9C:…:55:56`，可覆盖安装。版本 5 处已同步（APP_VERSION / APP_CHANGELOG 4 条 / version.json / sw.js v23 / versionCode 10022）。
- 预览版：`.workbuddy/preview-inject.js` 给种子用户 u1 设真实 `uploads/202612/de0f…jpg` 路径，并预置 `pushup_avatar_cache_v1`（内嵌真实头像 dataURL），演示「不依赖网络也能显示」；标题改为「头像修复预览版」。
- 验证：7 个脚本块 `node --check` 全过；无头 Chrome 实测我的页 / 动态页 / 编辑资料预览三处头像都从本机缓存加载（图片宽 349），模拟「上传成功 → 写缓存」通过，无 JS 错误。

## v1.52 本轮改动（2026-12-03，已发布）
> 用户反馈「动态我发了 9 张图片，看不到」，截图里最新动态只有一个灰色细横条 + 破图图标。**两个独立问题叠加**：

**① 9 张只传上去 1 张**：服务器 12/03 16:20 那条「随便发发」的 `workout.images` 只有 `uploads/202612/120830958614b33384c3ca0b.jpg` 一条（图片本身 200 image/jpeg 47,674 字节，带 WebView 请求头也 200）。根因是 `uploadPostImages()` 把 9 个 Blob 全 append 到同一个字段名 `file`（没写 `file[]`），PHP 的 `$_FILES` 遇到同名多文件只保留最后一份，服务端 `handle_upload` 的「统一成数组形式」兼容分支一直没起作用。改成 `file[]` 即可：PHP 会归一为 `$_FILES['file']` 且各字段为数组，**服务端 api.php 无需重新部署**。顺带加了数量不符时的 `console.warn` + toast，以及 413 的中文提示；更新了 `IMG_BUDGET` 里「base64 膨胀 33%」的过时注释（v1.47 起是 multipart）。

**② 那 1 张也加载不出来**：九宫格 `<img src="http://…/uploads/…" loading="lazy" onerror="this.style.opacity=.25">`，与 v1.50 头像不显示同病根（WebView 不加载 http 子资源）；`onerror` 只把图变半透明，`.pgrid.n1 .pcell{aspect-ratio:auto}` 又让容器塌成细条 → 截图里的灰条。v1.51 头像靠本机缓存 dataURL 修好，动态图这次照搬。

**改动（全在 index.html）**
- 新增末尾独立脚本块 `<script id="v152-post-images-cache">`：`postImgCacheGet/postImgCachePutBatch`（独立 key `pushup_post_image_cache_v1`，最多 54 张 / 2MB，带内存快照 `MEM` 避免重复解析）、`postImgSrc`（缓存优先，本次会话用 `BLOBS` objectURL）、`cachePostImages`（发布成功立刻缓存）、`schedulePostImgWarm`（云端/他人图片后台补缓存，90ms 批量、最多 12 并发）、`postImgRetry`（`<img>` 失败改用 fetch → objectURL + 写缓存，再失败显示可点按重试的 `.pimg-ph` 占位）。缓存独立 key，不塞回 `s.posts` —— `sSave()` 超 3.2MB 会主动 `delete p.images`。
- `postImagesHTML()` / `openImageViewer()` 全部走缓存与重试；去掉 `loading="lazy"`（图片已是本地数据，无网络开销）；`.pgrid.n1 .pcell` 改 `aspect-ratio:4/3`，加载失败也不塌条；老 base64 数据不再塞进 `data-img-url` 属性。
- 体检附带：`_postImgsById()` 与 `postImagesHTML()` 都从 `workout.images` 兜底（本地瘦身删过 `p.images` 时仍能看九宫格和大图）；大图查看器补 `onerror` 与 `.iv-slide{position:relative}`。
- 预览版：`.workbuddy/preview-inject.js` 加一条 9 图动态（`uploads/202612/pv_1..9.jpg`）+ 预置 `pushup_post_image_cache_v1`（9 张 jpeg dataURL，与真机 `shrink()` 产物同格式）+ mock `/upload` 按 `file[]` 数量返回路径。标题「九宫格图片修复预览版」。

**追加需求（同批预览）：今日目标排版 + 数据页数字跳动**
> 用户反馈「今日目标排版有问题」「数据页的数字跳动怎么不见了」。

- **排版根因**：v1.42 的 `.egg-chip`（彩蛋条）本来是卡片底部单独一行（带上虚线分隔），v1.48 加圆环时把 `.goal-card` 改成 `display:flex` 却没管它 → 彩蛋条变成第三个横排元素，把 `.goal-main` 挤窄，「今日目标」竖排、数字折行、文案折三行。改成 `flex-wrap:wrap`、`goal-main{flex:1 1 calc(100% - 76px)}`、`.goal-card .egg-chip{flex:1 1 100%}` 独占第二行。
- **数字跳动根因**：`playOdo()` 挂在被包装的 `renderStats()` 上，而 v1.47 的签名缓存让切到数据页时**只有数据变了才重渲染**；启动 `renderAll()` 那次动画在用户还停在记录页时就播完了，之后再切过去签名相同 → 不重渲染 → 永远看不到。改：`window.playOdo=playOdo` 暴露 + 250ms 去重（switchTab 与 socialOnEnter 会先后调用）、`switchTab` 和 `socialOnEnter` 的 data 分支 60ms 后补播、启动补播改为「仅数据页当时可见」。
- **其它 v1.48 动效体检**：圆环 `syncGoalRing`（包装 renderGoal + 点击 goalCard + 启动补一次）、图表切换/热力图/菜单/自动加载（点击或滚动触发）、保存打勾（包装 toast）、成就翻牌/彩蛋/周报（包装弹层函数）、同步胶囊（v1.51 已改）、桌面磁吸（resize）都**不经过签名缓存**，实测入口齐全、`toast("已保存")` 打勾正常。圆环百分比数字只在目标变化时跳、切回记录页不重播属预期，未改。
- **合并验证**：8 个 script 块 `node --check` 全过；无头 Chrome 实测卡片 `flex-wrap:wrap`、文字区 260px、「今日目标」标签高 15px（不再竖排）、彩蛋条在下一行；首次进数据页 9 个滚动位、切走再切回重播 9 个新数字位；九宫格仍 9/9 从缓存加载、大图 9/9、workout 兜底 9 格、失败占位、上传 9 张返回 9 个路径；无 JS 错误。

**追加需求（发版前）：数字跳动改成数值递增**
> 用户澄清「数字跳动的意思是，数字从小一直在跳到指定数字」—— 之前 `odo()` 做的是「逐位滑入」（每个数字字符从下方滑进来），理解错了。

- `odo()` 重写为计数动画：解析目标值（兼容 `<small>` / `<i>` 单位与千分位），从 0 起 800ms 先快后缓（`1-(1-k)^3`）递增到目标；用 16ms 定时器驱动而不是 rAF（后台/低性能也推进），`_odoToken` 让重播时旧帧循环自动停下，1.3s 兜底直接落定终值，绝不留下半截数字。
- `playOdo()` 选择器由 `#kpis .v,.stat3 .v` 改为 `#kpis .v,.wcmp-cell .wc-big`（数据页全部：4 个 KPI + 周环比两个），重播时清 `_odoRunning`；停用 `.odo`/`.odo i` 滑入 CSS，保留 `@keyframes odoIn` 给彩蛋名字动画。沿用「每次切进数据页重播」链路，圆环 100% 本来就是数值递增，未改。
- 验证：无头 Chrome 实测 KPI 目标 788 从 251 递增后落定 788、周环比 183 从 58 递增后落定 183、切走再切回又从 251 跳起、无 `.odo` 残留、九宫格 9/9、无 JS 错误。

**验证（合并）**：8 个 script 块 `node --check` 全过；无头 Chrome 实测九宫格 9/9 从缓存加载、单格 109px、大图查看器 9/9、workout 兜底 9 格、失败占位、上传 9 张返回 9 个路径、目标卡片换行/文字区 260px/彩蛋条换行、数值递增与重播、无 JS 错误。
**发布结果**：PUSHUP/main 代码 commit `7010dc40` ＋ docs commit，构建 run `47071888343` 成功，Release id `467480281`，`releases/latest` 指向 v1.52。APK `PUSHUP-v1.52.apk` 4,172,893 字节，sha256 `98043cde…5cbf`，签名 `5E:9C:…:55:56`，可覆盖安装。APK 内 `assets/public/index.html` 已核对含 v1.52 全部改动、sw v24；构建日志确认 versionCode 10023 / 签名一致；asset 下载 200 且哈希一致。版本 5 处已同步（APP_VERSION / APP_CHANGELOG 5 条 / version.json / sw.js v24 / versionCode 10023）。
**注意**：已发出的那条动态前 8 张从未上传到服务器，修完也找不回来，需重发 9 张验证。

## v1.53 本轮改动（2026-12-03，已发布）
> 用户反馈「保存完之后，有个弹出打勾的弹窗不在中间，偏移中间右下角，然后突然移动回弹到中间」。

- **根因**：`.save-check` 用 `left:50%;top:42%;transform:translate(-50%,-50%)` 居中，但入场动画 `@keyframes savePop` 每帧只写 `scale() rotate()`（100% 帧还是 `transform:none`），动画期间把定位位移整个覆盖 → 弹窗以左上角对齐屏幕 (50%,42%)，视觉偏右下；700ms 后加 `.out` 类，`saveOut` 又把 `translate(-50%,-50%)` 写回来 → 突然跳回中间。修：savePop 每帧补全 `translate(-50%,-50%)`，100% 帧用完整位移替代 `none`。
- **同类体检**：全库排查「keyframes 覆盖 translate 定位」：toast（用 transition）、`.lc-dot`（静态）、`pillIn`（帧内已带位移）、egg/badge/receipt（非 translate 定位）都无此问题，只有 savePop 一处。
- 验证：无头 Chrome 读 computed transform 的平移分量，出现帧/落定帧/淡出帧全程 `-37,-37`（= 74px 的 -50%）居中，无 JS 错误。修复时曾因脚本变量覆盖把第一次替换写丢，已重新落盘并复核（教训：连续 write_text 要先更新内存变量再写）。
- **发布结果**：PUSHUP/main 代码 commit `3094dafe` ＋ docs commit，构建 run `47074747784` 成功，Release id `467499365`，`releases/latest` 指向 v1.53。APK `PUSHUP-v1.53.apk` 4,172,863 字节，sha256 `8d70caa2…f5dd`，签名 `5E:9C:…:55:56`，可覆盖安装。APK 内核对含 keyframes 修复、sw v25；构建日志确认 versionCode 10024 / 签名一致；asset 下载 200 且哈希一致。版本 5 处已同步（APP_VERSION / APP_CHANGELOG 1 条 / version.json / sw.js v25 / versionCode 10024）。

## 3. 当前进度（改之前先对齐）

- **已发布 v1.53**（PUSHUP/main 代码 commit `3094dafe`，Release id `467499365`）：保存打勾弹窗全程居中修复；versionCode `10024` / sw v25 / 更新说明 1 条，详见上方「v1.53 本轮改动」。

- **已发布 v1.52**（PUSHUP/main 代码 commit `7010dc40`，Release id `467480281`）：九宫格图片修复 + 今日目标排版 + 数据页数字改成数值递增（每次进页重播）；versionCode `10023` / sw v24 / 更新说明 5 条，详见上方「v1.52 本轮改动」。

- **已发布 v1.51**（PUSHUP/main 代码 commit `2de593ab`，Release id `467412709`）：头像本机缓存显示 + 同步只在没网络时提示；versionCode `10022` / sw v23 / 更新说明 4 条，详见上方「v1.51 本轮改动」。

- **已发布 v1.50**（PUSHUP/main 代码 commit `999e4adb`，Release id `466930013`）：修复换头像不显示，versionCode `10021` / sw v22 / 更新说明 4 条，详见上方「v1.50 本轮改动」。

- **已发布 v1.48**（PUSHUP/main commit `70f7262e`，Release id `466846995`，`releases/latest` 指向它）：页面功能优化 1–5 + 仪式感动效 6–11 全量 + 动态滚动到底自动加载；versionCode `10019` / sw v20 / 更新说明 9 条。详见上方「v1.48 本轮改动」。
- **已发布 v1.49**（PUSHUP/main commit `e10fc1d8`，Release id `466887132`）：打孔屏顶部安全区修复，versionCode `10020` / sw v21 / 更新说明 3 条，详见上方「v1.49 本轮改动」。

- **已发布 v1.46**（PUSHUP/main commit `d1aa725`，Release id `458118537`，`releases/latest` 指向它）：= v1.45 全部 + 液态玻璃底栏（悬浮胶囊/强模糊/反光/滑动高亮滑块）+ 底栏只在 5 主 tab 显示 & 二级页补返回（myposts/recs/settings/library）+ 数据页周环比 + 周日首次弹本周周报 + 底栏双击回顶/长按记录补录。versionCode `10017` / sw v18 / 更新说明 5 条。
- **已发布 v1.45**（PUSHUP/main commit `5b94ae7`，Release id `458063803`，`releases/latest` 指向它）：= v1.44 全部 + ①「被回复的人收到红点」（消息页「XXX 回复了你」，被回复人 uid 用零宽字符编进 comment 的 text，`replyTarget()`/`stripReplyMark()` 解析，notif 生成 `k:"reply"` 事件）；②**真沉浸式状态栏**（`setOverlaysWebView(true)` + 透明底 `#00000000`，页面 `--surface` 透上来无分割线；图标随主题明暗自动切；开屏/底栏/二级页按 safe-area 留白）。versionCode `10016` / sw v17 / 更新说明 2 条。
- **悬浮胶囊底栏**（v1.46 已发布，参照图重做）——底栏改成两侧留边+大圆角+半透明玻璃的悬浮胶囊，选中项用 `--accent-soft` 高亮块包裹（`.tab.on`），5 个图标换实心（`ic-solid` 用 fill），内容是记录/数据/历史/动态/我的（**不做中间 + 按钮**）。相关：`.tabbar` 改 `position:absolute;left/right:12px;bottom:calc(18px+safe-area);border-radius:26px`，tab 间距 `gap:0`、左右 padding 0 收紧，`.screen` padding-bottom 118px、`feed-lock` 110px、`.lib-foot` 底距 92px、tabdot 位置微调。**液态玻璃**：`.tabbar` 用 `background:linear-gradient(半透明) + backdrop-filter:blur(26px) saturate(1.9)`，`::before` 顶部斜向反光、`::after` 底部内阴影，`.tab.on` 半透明主题色光片 + 内高光；`body.dark .tabbar` 单独降白色高光防发灰。
- **底栏显隐 + 二级页返回**（v1.46 已发布）：`switchTab()` 里 `barless` 改成 `!MAIN_TABS[name]`（5 主 tab 才显示底栏，10 个二级页全部隐藏）；把 `.pg-back` 提为全局样式、新增 `.head-row.has-back`（返回键+标题成组、右侧靠右），给缺返回的 4 个页 **myposts / recs / settings / library** 补了左上返回按钮（`onclick="handleAppBack()"`，走 SUB_PARENT 回父页）。badges/rank/notif 原本已有 `.bg-back`、friends/post 有 `.back-btn`、user 有 `.pg-back`，未动。
- 全 15 页遍历验证：5 主 tab 底栏显示、10 二级页底栏隐藏且都有返回；截图核对 settings/myposts/recs/library 返回键位置正常。
- **v1.46 第二批功能**（已发布）：①**底栏滑块动画**：`#tabSlider` 玻璃滑块随 tab 平滑移动（`moveTabSlider()`/`refreshTabSlider()`，`.tab.on` 只变色不再自带背景），切主 tab 定位、二级页隐藏、resize/orientation 重算。②**数据页周环比**：`renderWeekCmp()` 在 `#kpis` 下渲染「本周 vs 上周」个数/天数对比 + 涨跌箭头 + 提示语（`weekStat(0,true)` vs `weekStat(1,false)`，注意 offset=1 是上周，因 `weekStartDay` 是减 offset*7）。③**周日首次打开弹本周周报**：`maybeShowSundayWeekReport()`，`getDay()===0` 且当天没弹过（`localStorage pushup_weekreport_seen`）且有数据才弹，开屏后 3.4s 弹 `openWeekReport()`。④**底栏手势**：`bindTabGestures()`（幂等，`__tgBound` 防重绑，初始化重试 8 次）——双击同一 tab 回顶部、长按「记录」展开添加面板补录、长按其它 tab 回顶部。
  - **踩坑**：`renderWeekCmp` 里直接调 `weekStat` 若运行期顺序不巧会抛 `ReferenceError` 打断整段主脚本（连带 bindTabGestures 不执行）；已加 `typeof weekStat==="function"` 守卫。
- **v1.47 预览（本地未发布）——UI 改 COUI 风格 + 修切页闪动**：
  - **视觉体系**：参照 `ItosEO/COUI-Kit` 的 Web 版 token（`Pages/style.css`）改为 ColorOS「凝光视效」。`:root`/`body.dark` 换中性表面（浅底 `#F8F9FB` / 卡 `#FFF` / 次级 `#EFF2F5`，深 `#000`/卡 `#1A1A1A`/副 `#333`）——**用户明确不要灰色背景，灰色底一律别用**；动作行 `.trow`、`.exp-box`、`.upd-log`、`.detail .di`、`.cel-compare`、`.sh-note`、`.ins-row`、`.workout-box`、`.fcms`、`.note-input` 已全部改白底+细边框，强调色默认 COUI 蓝 `#0080FF`/深色 `#1A8CFF`；`--radius:28px`、新增 `--radius-item:18px`/`--radius-pill:999px`。**8 套配色简化为只覆盖强调色**（底色统一中性，COUI 做法）。新增 `<style id="v147-coui">` 覆盖层：卡片 28、条目 18、胶囊按钮、细边框、柔阴影；日期条去彩边框；目标卡 idle 虚线改实线。
  - **修闪动**：① 删 `.page{animation:fade}`（每次切页 `display` 变化重播动画＝闪的主因）；② `switchTab` + `socialOnEnter` 两处 `renderStats()/renderHistory()` 改为**数据签名缓存** `dataSigChanged(key,sig)`（`statsSig()`/`historySig()` 用 `_dataFingerprint()`+日期+主题+statDate/curMonth/selDate/REC_RANGE），内容没变就复用 DOM、变了才重建。签名在 `renderStats`/`renderHistory` **渲染成功后才写入**（`_markSig()`/末尾赋值），不能在开头写。
- **v1.47 第三批（本地未发布）——体验修复 + 动态发图**：
  - **记录页草稿**：`REC_DRAFT` + `saveRecordDraft()`（离开记录页时存）/`restoreRecordDraft()`（回来还原）/`clearRecordDraft()`（保存后清）；`_recSameAsSaved()` 判断是否真有改动。`switchTab` 开头调 save、record 分支 fillRecord 后调 restore；`saveRecord()` 两处 `saveAll()` 后调 clear。
  - **补录日期保留**：record 分支改成 `else if(fromTabBar&&!REC_DRAFT){curDate=todayStr();}`（有草稿或非点底栏进入时都保留日期）。
  - **弹窗全可滚**：`.sheet{max-height:88vh;max-height:88dvh;overflow-y:auto}`。
  - **返回按钮统一**：`.bg-back` 38→36px、圆角13→12；`.back-btn` 40→36px、圆角13→12，三套视觉统一。
  - **动态发图**：`POST_IMGS` 数组（≤9）、`pickPostImages()`/`onPostImagesPicked()`/`compressImage()`（canvas 压到长边 1080 q=0.65）/`renderPostImgs()`/`removePostImg()`/`clearPostImgs()`；`postImagesHTML(p)` 渲九宫格（`.pgrid.n1~n9`，1 张大图、2/4 两列、其余三列）；`openImageViewer(pid,idx)`/`ivGo()`/`closeImageViewer()` + `bindViewerGestures()`（pointer 事件：左右滑切换、双指缩放 1~4x、放大后单指拖动、轻点退出、滚轮缩放）。图片存 `workout.images`（不动后端表），云端拉取时归一化到 `p.images`。APP_VERSION v1.47。
  - **v1.47 体检修复（4处）**：① `.cell.future` 写死 `#F4F6F8` 导致深色下日历全白 → `var(--soft)`；② `.wcmp-cell` 灰底太突兀 → `rgba(0,0,0,.025)`+边框，深色 `rgba(255,255,255,.05)`；③ 键盘收起底栏不恢复 → `bindKeyboardTabbar` resize 改为只看 `kbOpen`，不再看焦点；④ 周环比空白 → `weekStat` 在第 3 个 script 块定义，初始化时未就绪 → 用 `setTimeout(renderWeekCmp,0/300)` 补渲染。
  - **重要结构认知**：index.html 有 4 个 `<script>` 块，跨块依赖（函数在第 3/4 块定义、第 1 块调用）必须用 `setTimeout` 延迟，否则静默失败。
  - **v1.47 已部署到服务器**（2026-12-03）：`api.php` 已更新、`uploads/` 755 www:www、Nginx `pushup-27080.conf` 加了 `client_max_body_size 12m` + `location ^~ /pushup/uploads/`（禁执行脚本），`profiles.avatar` 列已存在。备份：`api.php.bak`、`pushup-27080.conf.bak_v147`。
  - **宝塔面板访问方式（重要）**：`https://154.12.36.171:27000/<安全入口>`，**必须带浏览器 User-Agent 否则 404**；API 为 `POST /接口?action=方法` + `request_time`/`request_token=md5(time+md5(KEY))`。13.2 版 `/sites`、`/nginx`、`/database` 接口不可用；文件类接口可用（`CreateDir` 的 `path` 要传完整路径；`SaveFileBody` 不能创建新文件，需先 `CreateFile`）。
  - **PHP 坑**：`api.php` 的 `route()` 在第 83 行就 exit，**任何 const/函数定义都必须写在它之前**，否则运行时 Undefined constant。
  - **v1.47 图片头像**：`profiles.avatar` VARCHAR(191) 存 `uploads/xx.jpg`（空=用 emoji）；后端 TABLES/PATCH 白名单/insert_row/bundle 都已带 avatar；前端 `sAv()` 有图片就渲染 `<img class="av-img">` 否则 emoji；编辑弹窗「上传照片」复用 `uploadPostImages([blob])`；迁移脚本 `mysql/migrate-v1.47.sql`。
  - **踩坑提醒**：改完 index.html 必须用 `node --check` 逐块检查 `<script>`（提取 4 个块分别 check），曾因多一个 `};` 整页白屏。
  - **服务器访问**：宝塔 API 密钥已知，但**面板端口 8888 未对外开放**（只有 27022/27080/27443 三个 nginx 网站端口），宝塔 API 调用全 404。本机出口 IP `117.182.167.45`。部署脚本 `tools/deploy_upload.py` 已备好，端口通即可执行。
  - **v1.47 图片改真上传**：后端 `mysql/api.php` 新增 `?path=/upload`（`handle_upload()`，登录才可传、只收 jpg/png/webp、单张≤2MB、最多9张、存 `uploads/年月/随机名`、只返回相对路径）；前端 `imgUrl(path)` 统一拼地址（兼容老 base64）、`POST_IMGS=[{blob,url,size}]`、`uploadPostImages()` 先传图再发正文、`syncPostBtn()` 离线置灰、`submitPost()` 离线直接拦截。**部署步骤见 `mysql/UPLOAD-DEPLOY.md`**（Nginx 必须 `client_max_body_size 12m` + 放行 uploads）。
  - **v1.47 图片体积/存储/返回键三项加固**：`imgPlan(count)` 按张数选自适应压缩档位 + `IMG_BUDGET=850KB` 超预算 `recompressAll()` 再压；`compressImage(file,cb,opt)` 支持传 side/q；`sSave()` 加 `SOC_MAX_BYTES=3200KB`，超限从最旧动态删 images（云端可拉回）；`handleAppBack()` 开头先关 `#imgViewer`；`friendDays/rankRows` 加载态区分「加载中/未同步」。
  - **注意**：`page-post`（详情页）是 v1.43 卡片化后的死代码，`switchTab("post")` 全文件 0 次调用；`openPostDetail()` 实际等于 `focusPost()`（只滚动定位到 feed 卡片）。别在详情页上花时间。
- **旧仓库历史**：v1.44 `4d8abe3`（评论可回复某人，发布在迁库前）、v1.43 `521a5bc`（动态页卡片化重构）、v1.42 `c0c063b`（目标只算俯卧撑/自定义动作/彩蛋）。
- 注：v1.45 是通过 Git Data API 提交到 PUSHUP/main 的（git push 因 github.com:443 超时不通）。本地目录 git 历史仍是旧 lite 历史，内容以 PUSHUP/main 为准。

---

## 4. 功能清单

**5 个主 tab**
- **记录**：每天打卡俯卧撑个数/体重/臂围/备注，常用动作一按填；每日目标（只统计名称含「俯卧撑」的动作）+ 完成掉彩蛋；今日提醒。
- **数据**：日历热力、累计统计、体重折线图、周报（可发动态）。
- **历史**：按日/月看记录、月度统计。
- **动态**：卡片列表（默认 15 条可展开），发动态附今日成果/周报快照，点赞、**评论 + 回复**、内联展开；点赞人和评论直接显示；顶部「动态」标题 + 消息/排行榜/找朋友/发动态按钮；下拉刷新。
- **我的**：资料编辑、训练天数/累计/连续统计、成就墙、我的动态、体重臂围、设置（8 套配色 × 浅色/深色/跟随系统）、接口地址、更新日志。

**二级页 / 功能**
- **消息页**：谁赞了/评论了/回复了你，未读红点（铃铛 + 底栏），点开定位并高亮对应动态，全部已读。
- **排行榜**：独立页面，总榜（按健身天数，非连续）+ 月榜 + 周榜，并列同名次、距上一名提示。
- **找朋友 / 个人主页**：用户列表、他人主页（滑入过渡）、公开训练记录、成就墙、关注/聊天入口。
- **动作库**：自定义动作本机与云端按 id 合并、删除记墓碑；分类可横滑。
- **成就**：多枚徽章（`BADGES`），达成弹窗。
- **彩蛋**：14 种普通/稀有/传说（`EGGS`），图鉴存本机 `pushup_egg_day_v1`/`pushup_egg_album_v1`。
- **检查更新**：优先自建服务器 `version.json`，GitHub Release 兜底；带超时与进度提示。

---

## 5. 关键文件地图

| 文件 | 作用 / 改动入口 |
|---|---|
| `index.html` | **主战场**，全部前端。搜索关键函数/标识定位：`APP_VERSION`（版本号）、`APP_CHANGELOG`（更新日志）、`UPDATE_ENDPOINTS`（更新源）、`API_BASE_DEFAULT`（接口地址）、`sLoad/sSave`（本地数据）、`syncCloud`（同步）、`sendComment`（发评论/回复）、`renderFeed`/`postCardHtml`（动态卡片）、`v141-notif-js`（提醒）、`BADGES`/`EGGS`（成就/彩蛋）、`--safe-top`/`v149-safe-top-js`（顶部安全区）、`sAv`/`sAvFallback`/`applyAccountProfile`、`v151-avatar-cache`（头像缓存）、`v152-post-images-cache`（动态图片缓存）、`uploadPostImages`（多图上传）、`postImagesHTML`（九宫格）、`v148-style`（目标卡片 flex-wrap）、`v148-js`（`playOdo` 重播） |
| `version.json` | 版本唯一来源：`version`/`tag`/`apk`/apkUrl/`changelog`。**必须与 `index.html` 的 `APP_VERSION` 一致** |
| `sw.js` | Service Worker，缓存名 `pushup-transition-vNN`，每次发版递增（清旧缓存） |
| `.github/workflows/build-apk.yml` | 构建 workflow（**仅 `workflow_dispatch` 手动触发**），里面写死 `versionCode 10024`；v1.49 起注入 `windowLayoutInDisplayCutoutMode=shortEdges`。发布步骤 `if:false`，Release 要手动建 |
| `native/PUSHUPBridge.java` | Capacitor 原生插件：`saveFile`/`installApk`/`setReminder`/`requestNotifyPermission`/`saveImage`，**v1.49 加 `getSafeTop()`** 读状态栏/挖孔安全高度（dp）。构建时由 workflow 拷进 android 工程并替换包名 |
| `capacitor.config.json` / `package.json` | Capacitor 壳配置、包名、依赖、打包脚本 |
| `mysql/api.php` / `schema.sql` / `config*.php` | 后端单文件接口与表结构。**表字段固定**（见第 7 节），加字段要动数据库，谨慎 |
| `signing/debug.keystore` | 签名密钥，勿换，否则老用户无法覆盖安装 |
| `icons/` | 应用图标 |

**工作区交付目录**：`C:/Users/11922/WorkBuddy/2026-11-10-17-54-07`（预览 HTML、APK、日志都放这里；预览由 `.workbuddy/build_preview.py` + `preview-inject.js` 生成）。

---

## 6. 怎么改（重点，接手 AI 必读）

### 版本号同步清单（发新版时 4 处一起改）
1. `index.html` → `const APP_VERSION="vX.XX"`
2. `index.html` → `APP_CHANGELOG` 数组**顶部/末尾加本版条目**
3. `version.json` → `version`/`tag`/`apk`/`apkUrl` + `changelog`（**与 APP_CHANGELOG 逐条一致**）
4. `sw.js` → 缓存名 `pushup-transition-vNN` 递增
5. `.github/workflows/build-apk.yml` → `versionCode 100XX` 两处（`re.sub` 和 print）

### 构建 / 发布流程（实操）
1. 提交到 `PUSHUP` 的 `main`：`git push` 常不稳，用 `env -u http_proxy -u https_proxy -u HTTP_PROXY -u HTTPS_PROXY git -c http.proxy= -c https.proxy= push origin main`；再失败用 GitHub Git Data API。
2. 触发构建：`POST /repos/simplejuzi/PUSHUP/actions/workflows/build-apk.yml/dispatches`，body `{"ref":"main"}`。
3. 轮询 run 成功 → 取 `actions/runs/<id>/artifacts` → 下载 zip 解压出 APK。
4. **手动建 Release**（workflow 的发布步骤是 `if:false`）：`POST /repos/simplejuzi/PUSHUP/releases`，`tag_name`/`name`/`body`(更新说明)/`make_latest:"true"`，**不要传 `target_commitish`**（省略即可，默认 main）。
5. 上传 asset：`POST uploads.github.com/repos/simplejuzi/PUSHUP/releases/<id>/assets?name=PUSHUP-vX.XX.apk`，Content-Type `application/octet-stream`。
6. 验证：`releases/latest` 指向新 tag，API 下载 asset 返回 200。
- 所有 GitHub API / curl 一律加 `--noproxy '*'`；token 在 remote URL / 环境变量里。

### 红线（别碰）
- **不改数据库字段、不动服务器**：按用户约定「宝塔那套先不动，服务器没传任何文件」。新功能尽量用现有字段（如回复信息塞进 comment 的 `text`，用零宽字符编码 uid，旧版不可见、新版可解析）。
- **兼容旧数据、不要丢**：本地与云端按 id 合并、删除记墓碑；新增逻辑不能覆盖老数据。
- **更新日志只写本版本内容**，不累积历史版本条目（见第 9 节）。
- **没叫上传/构建就不要 push 或打包**；正式代码等用户下指令再落地。

### 常见坑
- `index.html` 是大文件，工作区多为 CRLF；用 GitHub API 提交时 blob 要走 `git cat-file blob` 取仓库里的 LF 内容，否则 tree SHA 不一致。
- 预览脚本会吞顶层语句：新功能尽量写成独立 `<script>` 并用 `typeof` 防御，或写进主脚本；`const` 变量如需被别处覆盖改 `var`。
- 带 `g` 标志的正则 `String.match()` 返回字符串数组、**没有捕获组**；要提取捕获组得用不带 `g` 的正则（踩过：`replyTarget`）。
- 无头 Chrome 截图验证时 `--window-size=390` 实际视口会被撑到 500px，要注入 CSS 强制 `.phone{width:390px!important}` 才准。

---

## 7. 后端与数据

- 接口：`http://154.12.36.171:27080/pushup/api.php`（宝塔 13.2 / MySQL 8.0.46 / PHP 8.2 / Nginx 1.26，库 `pushup`）。服务商只放行 27022/27080/27443；SSH 用 22。非标端口不通先查 UFW。
- 表（`schema.sql`）：`profiles`(id,name,emoji,created_at)、`posts`(id,uid,text,workout,ts)、`post_likes`(post_id,uid,ts)、`post_comments`(id,post_id,uid,text,ts)、`records`(uid,d,payload,updated_at)、`settings`(uid,favs,custom,cats,nickname,theme,palette,updated_at)。**字段固定，改要动数据库**。
- 服务器部署：网站目录只放 `api.php`/`config.php`/`config.local.php`；`schema.sql`/`import.php` 等放 `/www/server/pushup-backend/`，Nginx 禁止外部访问。
- 云端未迁移老 Supabase 账号，库目前基本是空的；迁移待用户提供导出数据。

---

## 8. 已知问题 / 待办
- 检查更新的 jsdelivr 镜像（第三兜底）有 CDN 缓存，发版后数小时内可能仍显示旧版本号；主用 GitHub API，不影响更新检测。
- 提醒是**本地计算 + 依赖同步**，不是服务器推送：对方要打开 App 同步到新评论后才会看到红点。
- 目前是 `assembleDebug` + 调试密钥（`debuggable=true`）；上架正式商店需改 release 构建和隐私政策，但按用户约定「上架前三项不要提、找回密码不做」。
- 旧 Supabase 账号未迁移，库 0 用户，用户需重新注册。
- 本文档需**每次改动同步更新**（见第 9 节约定）。

---

## 9. 协作约定（用户明确规定，接手 AI 必须遵守）

1. **交付格式**：要「预览版」→ 只给预览 HTML + 一份简短日志；要「上传构建 APK」→ 只给 APK + 一份简短日志。不主动发方案文档、不写长篇汇报。没叫上传/构建就不要 push 或打包。
2. **更新日志**：每个版本的 changelog **只写本版本改动**，不把历史版本条目堆进去（`APP_CHANGELOG` + `version.json` + Release notes 三处一致）。
3. **动手前先征询**：用户让做功能/改 bug 时，先给简短建议并问：①有没有要优化/增加的 ②方案合不合适、是否继续 ③是否要扩展或衍生其他功能。确认后再做。
4. **本文活文档**：每次改动后同步更新本文件（版本进度、功能状态、改动了什么），保证接手方永远看得到最新状态。
