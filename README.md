# proxy-rules / clash-rules

个人使用的 Clash / Clash.Meta 以及 sing-box 代理规则集合。

## 📁 规则分类

| Clash (YAML) | sing-box (JSON / SRS) | 说明 |
|--------------|------------------------|------|
| `ai/ai.yaml` | `ai/ai.json`, `ai/ai.srs` | AI 服务代理规则（OpenAI、Claude、Gemini、Copilot 等） |
| `custom/custom_direct.yaml` | `custom/custom_direct.json`, `custom/custom_direct.srs` | 自定义直连规则 |
| `custom/custom_proxy.yaml` | `custom/custom_proxy.json`, `custom/custom_proxy.srs` | 自定义代理规则 |

## 🚀 使用方法

### 1. sing-box

在 sing-box 的 `config.json` 配置文件中添加 `rule_set`：

```json
{
  "route": {
    "rule_set": [
      {
        "tag": "ai-rules",
        "type": "remote",
        "format": "source",
        "url": "https://raw.githubusercontent.com/chenzhiguo/clash-rules/main/ai/ai.json",
        "download_detour": "proxy"
      },
      {
        "tag": "custom-direct-rules",
        "type": "remote",
        "format": "source",
        "url": "https://raw.githubusercontent.com/chenzhiguo/clash-rules/main/custom/custom_direct.json",
        "download_detour": "proxy"
      },
      {
        "tag": "custom-proxy-rules",
        "type": "remote",
        "format": "source",
        "url": "https://raw.githubusercontent.com/chenzhiguo/clash-rules/main/custom/custom_proxy.json",
        "download_detour": "proxy"
      }
    ],
    "rules": [
      {
        "rule_set": "ai-rules",
        "outbound": "🤖 AI"
      },
      {
        "rule_set": "custom-direct-rules",
        "outbound": "direct"
      },
      {
        "rule_set": "custom-proxy-rules",
        "outbound": "proxy"
      }
    ]
  }
}
```

> **提示**：如果使用二进制 `.srs` 规则集，只需将 `format` 改为 `"binary"`，并将 `url` 结尾改为 `.srs` 即可。

---

### 2. Clash.Meta / Mihomo

在配置文件中添加规则提供者：

```yaml
rule-providers:
  ai:
    type: http
    behavior: classical
    url: "https://raw.githubusercontent.com/chenzhiguo/clash-rules/main/ai/ai.yaml"
    path: ./ruleset/ai.yaml
    interval: 86400

  custom-direct:
    type: http
    behavior: classical
    url: "https://raw.githubusercontent.com/chenzhiguo/clash-rules/main/custom/custom_direct.yaml"
    path: ./ruleset/custom_direct.yaml
    interval: 86400

  custom-proxy:
    type: http
    behavior: classical
    url: "https://raw.githubusercontent.com/chenzhiguo/clash-rules/main/custom/custom_proxy.yaml"
    path: ./ruleset/custom_proxy.yaml
    interval: 86400
```

然后在规则中引用：

```yaml
rules:
  - RULE-SET,ai,🤖 AI
  - RULE-SET,custom-direct,DIRECT
  - RULE-SET,custom-proxy,🚀 Proxy
```

## 🔄 规则自动转换

更新 Clash YAML 规则后，可运行脚本一键同步生成 sing-box 规则（JSON 及二进制 SRS）：

```bash
python3 convert.py
```

## 📝 许可证

[MIT License](./LICENSE)

