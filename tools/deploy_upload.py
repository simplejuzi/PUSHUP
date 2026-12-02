#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PUSHUP v1.47 一键部署（宝塔 API 版）
用法：python deploy_upload.py <宝塔地址:端口> <API密钥>
例如：python deploy_upload.py http://1.2.3.4:8888 x7NEV...
会做 4 件事：
  1. 备份并上传新的 api.php
  2. 创建 uploads 目录，权限 755 / www:www
  3. 在 Nginx 站点配置里加 client_max_body_size 和 uploads 静态规则
  4. 执行数据库 ALTER 加 avatar 列（如果还没有）
"""
import hashlib, time, urllib.request, urllib.parse, json, ssl, sys, os, io

BASE = sys.argv[1].rstrip("/") if len(sys.argv) > 1 else ""
KEY = sys.argv[2] if len(sys.argv) > 2 else ""

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_DIR = "/www/wwwroot/pushup"
API_LOCAL = os.path.join(HERE, "api.php")


def sign():
    t = str(int(time.time()))
    k = hashlib.md5(KEY.encode()).hexdigest()
    return t, hashlib.md5((t + k).encode()).hexdigest()


def call(path, data=None, files=None):
    """调用宝塔 API。files: [(field, filename, bytes)]"""
    t, tok = sign()
    d = dict(data or {})
    d["request_time"] = t
    d["request_token"] = tok
    url = BASE + path
    ctx = ssl._create_unverified_context()
    op = urllib.request.build_opener(
        urllib.request.ProxyHandler({}),
        urllib.request.HTTPSHandler(context=ctx),
    )
    if files:
        boundary = "----pushup" + tok[:12]
        body = io.BytesIO()
        for k, v in d.items():
            body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"\r\n\r\n%s\r\n" % (boundary, k, v)).encode())
        for field, fname, content in files:
            body.write(("--%s\r\nContent-Disposition: form-data; name=\"%s\"; filename=\"%s\"\r\n"
                        "Content-Type: application/octet-stream\r\n\r\n" % (boundary, field, fname)).encode())
            body.write(content)
            body.write(b"\r\n")
        body.write(("--%s--\r\n" % boundary).encode())
        req = urllib.request.Request(url, data=body.getvalue(), method="POST")
        req.add_header("Content-Type", "multipart/form-data; boundary=" + boundary)
    else:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(d).encode(), method="POST")
        req.add_header("Content-Type", "application/x-www-form-urlencoded")
    try:
        r = op.open(req, timeout=30)
        return r.read().decode("utf-8", "replace")
    except Exception as e:
        return "ERR " + repr(e)


def main():
    if not BASE or not KEY:
        print("用法: python deploy_upload.py http://IP:端口 API密钥")
        return 1
    api_local = io.open(API_LOCAL, encoding="utf-8").read()
    print("本地 api.php %d 字节" % len(api_local.encode()))

    print("\n[1/4] 备份旧 api.php")
    print(call("/files?action=CopyFile", {"sfile": SITE_DIR + "/api.php", "dfile": SITE_DIR + "/api.php.bak"}))

    print("\n[2/4] 上传新 api.php")
    print(call("/files?action=SaveFileBody",
               {"path": SITE_DIR + "/api.php", "data": api_local, "encoding": "utf-8"}))

    print("\n[3/4] 建 uploads 目录")
    print(call("/files?action=CreateDir", {"path": SITE_DIR, "name": "uploads"}))
    print(call("/files?action=SetFileAccess", {"path": SITE_DIR + "/uploads", "access": "755", "user": "www"}))

    print("\n[4/4] 请在宝塔面板手动改 Nginx（API 改配置风险高，建议手动）")
    print("""
  网站 → 设置 → 配置文件，server{} 里加：

    client_max_body_size 12m;

    location ^~ /pushup/uploads/ {
        expires 30d;
        location ~* \\.(php|phtml|phar)$ { deny all; }
    }
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
