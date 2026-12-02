# 图片上传 · 部署步骤

动态发图改成「图片上传到服务器，数据库只存路径」。
后端 `api.php` 和 App 都已改好，**只需要在服务器上做下面 3 件事**。

---

## 1. 上传新的 api.php

用宝塔文件管理，把本地 `mysql/api.php` 覆盖到服务器：

```
/www/wwwroot/你的网站/pushup/api.php
```

覆盖前建议先备份旧的（改名 `api.php.bak`）。

---

## 2. 建 uploads 目录并给权限

宝塔「文件」里进到 `pushup` 目录，新建文件夹 `uploads`，权限设 **755**、所有者 **www**。

或者 SSH 里执行：

```bash
cd /www/wwwroot/你的网站/pushup
mkdir -p uploads
chown -R www:www uploads
chmod -R 755 uploads
```

> 没建也问题不大：api.php 会自己尝试创建（`mkdir`），但父目录不可写时会失败，所以建议手动建。

---

## 3. 改 Nginx 两处配置（关键）

宝塔 →「网站」→ 你的站点 →「设置」→「配置文件」，找到 `server { ... }` 里面，加／改这两项：

```nginx
# ① 放开上传体积：默认只收 1MB，9 张图会被拒
client_max_body_size 12m;

# ② 让 uploads 只当静态图片用，禁止执行任何脚本（安全必备）
location ^~ /pushup/uploads/ {
    expires 30d;
    add_header Cache-Control "public, max-age=2592000";
    # 只允许图片类型，其他一律 403
    location ~* \.(php|phtml|php5|php7|phar|html|htm)$ {
        deny all;
    }
}
```

改完点「保存」，宝塔会自动 reload Nginx。

> 如果 `client_max_body_size` 已经存在（别的值），直接把值改成 `12m`，不要重复写两行。

---

## 4. 验证

浏览器直接打开：

```
http://154.12.36.171:27080/pushup/api.php?path=/ping
```

应该返回 `{"ok":true,...}`。

然后在 App 里发一条带图的动态，正常应该几秒内发出。发完可以到服务器的
`pushup/uploads/年月/` 目录里看到图片文件。

---

## 出问题看这里

| 现象 | 原因 | 处理 |
|---|---|---|
| 发图提示「上传失败 HTTP 413」 | `client_max_body_size` 没改或没 reload | 改成 `12m` 后保存配置 |
| 提示「上传目录不可写」 | uploads 权限不对 | `chown -R www:www uploads && chmod -R 755 uploads` |
| 提示「未登录」 | 登录状态过期 | 退出重新登录 |
| 图片发出来了但显示不出来 | uploads 路径没被 Nginx 放行 | 检查 `location ^~ /pushup/uploads/` 这段 |
| 提示「不是 jpg/png/webp 图片」 | 传了 HEIC 等格式 | 目前只支持三种常见格式 |

---

## 说明

- 图片**只在点「发布」时才上传**，中途取消不会浪费流量。
- 上传前会先压缩（长边 1080~760、按张数自适应），单张通常 60~150KB。
- 服务器上按 `uploads/202612/随机名.jpg` 存放，文件名随机、不可猜。
- **数据库里只存路径**，所以动态数据很小，之前「本地缓存被图片撑爆」的问题一并解决。
- 老动态里的图片是 base64 存在消息体里的，新版本仍然能正常显示，不会坏。
