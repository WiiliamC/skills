---
name: wechat-send
description: 通过已配置的 PushPlus 向用户本人微信发送消息。用于“发微信”“微信通知我”“发送微信测试消息”等明确发送请求；仅创建文案不触发发送。
---

# 微信发送

使用本 skill 的 `scripts/send.py`，通过 PushPlus 微信公众号渠道发送给 Token 对应的用户本人。配置文件位于 skill 根目录 `.env.pushplus`；脚本按自身路径定位文件，不依赖当前工作目录，无第三方 Python 依赖。

用户明确要求发送时直接执行，不重复确认。仅创建或安装本 skill 不代表授权额外发送消息。根据当前请求组织标题和正文，不附带无关项目资料。

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/wechat-send/scripts/send.py" --title '通知标题' --content '消息正文'
```

多行或包含 shell 特殊字符的正文先写入临时 UTF-8 文件，再使用 `--content-file /绝对路径/正文.txt` 替代 `--content`。使用安全的 shell 引用，不将未经转义的正文拼入命令。使用 Python 3.9+；自定义安装位置时替换脚本路径。

- 配置已保存于 `.env.pushplus`，不要打印、复述 Token 或将凭据提交、打包、公开分享。环境变量可覆盖同名配置项。需要分享 skill 时排除真实配置文件。
- 固定使用 `wechat` 渠道，不传群组或好友参数。此 skill 不用于其他收费渠道或群发。
- 脚本每次只提交一次请求。网络超时或连接异常可能发生在服务端接收之后，报告状态不确定，不自动重试。再次发送须有用户指示。
- 返回 `code=200` 仅表示 PushPlus 已受理，不能声称已送达。告知标题与受理结果；用户确认收到后才确认到达。非 200 时报告错误并停止。
- 沙箱阻止网络时按工具权限机制申请联网执行；保持 HTTPS，不通过关闭证书校验或改用 HTTP 规避错误。

接口依据：[PushPlus 消息接口文档](https://www.pushplus.plus/doc/guide/api.html)。普通发送不需要 AccessKey；查询最终投递状态另需配置开放接口凭据，不以消息 Token 冒充 AccessKey。
