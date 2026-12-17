# 第三方组件与许可说明

派虫抖音框架发行包包含或依赖下列第三方组件。各组件继续受其原始许可条款约束；[派虫抖音框架许可协议](LICENSE.md)不改变、不限制你依据这些第三方许可享有的权利。

本清单列出主要直接依赖，非穷尽清单。更完整的组件、版本和许可证文本以实际发行包内的随附文件及上游项目发布内容为准。

## 主要 Python 运行时组件

| 组件 | 版本 | 许可 |
|---|---|---|
| Python | 3.13 | Python Software Foundation License |
| PyInstaller | 6.22.3 | GPL-2.0-or-later，附允许分发非自由程序的 Bootloader Exception |
| requests | 2.34.2 | Apache-2.0 |
| urllib3 | 2.8.0 | MIT |
| idna | 3.20 | BSD-3-Clause |
| certifi | 2026.11.20 | MPL-2.0 |
| charset-normalizer | 3.5.3 | MIT |
| qrcode | 8.2 | BSD |
| Pillow | 13.0.0 | MIT-CMU |
| websockets | 17.4 | BSD-3-Clause |
| cryptography | 51.0.1 | Apache-2.0 或 BSD-3-Clause |
| customtkinter | 6.0.0 | MIT |
| curl_cffi | 0.17.0 | MIT；随附 libcurl 按其 curl license |
| lz4 | 4.4.5 | BSD |
| darkdetect | 0.8.0 | BSD-3-Clause |
| setuptools | 84.2.1 | MIT |
| 其他间接依赖 | 随发行包提供 | 各上游许可 |

Tcl/Tk 随 Python 运行时提供，适用其 BSD 风格许可；相关许可文本可在 Python 安装目录或发行包内的 `_tk_data/license.terms` 查阅。

## Node.js 运行时和登录 SDK 依赖

- **Node.js 22.x** 随登录 SDK 运行时提供，适用 Node.js 的 MIT 许可及其打包的第三方组件许可。
- `esbuild`、`tsx` 等 npm 组件适用各自的 MIT 许可；其 LICENSE 文件随相关目录分发。
- 登录 SDK 中使用的其他脚本、数据传输、设备环境和平台接口组件，其权利归各自权利人所有，以其随附文件或上游发布条款为准。

## 平台相关组件

软件运行时会访问抖音/字节跳动的公开网页接口，并使用随包提供的设备环境、签名和安全校验相关组件。这些组件的相关权利归各自权利人所有；本章节和本项目许可协议不授予你单独提取、复制或再利用这些组件的权利。

## 获取完整许可文本

- 部分 Python 包的 `LICENSE`、`NOTICE`、`COPYING` 文件已随发行包 `_internal` 下的 `*.dist-info` 或其他目录附带。
- 其他组件的完整许可文本请查看对应上游项目的发行包或代码仓库。
- 若你计划再分发本软件或用于商业发布，建议在发布前由权利人核对所有第三方组件的署名、许可文本和再分发义务。

如认为本清单遗漏了某项必须保留的声明，请通过 QQ 群 **316795106** 联系作者，不要公开发布账号凭据或客户数据。
