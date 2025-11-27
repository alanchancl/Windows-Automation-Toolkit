# 🔥 Windows Auto Hotspot (开机自动开启热点)

> **专为 Windows 笔记本/台式机用户打造的移动热点自动开启工具。**
> 
> 摆脱每次重启电脑后都要手动去设置里点“移动热点”的繁琐，实现开机即享 Wi-Fi。

![PowerShell](https://img.shields.io/badge/PowerShell-5.1%2B-blue.svg) ![Platform](https://img.shields.io/badge/Platform-Windows%2010%2F11-win.svg)

## 📖 痛点与背景

Windows 系统处于节能或安全考虑，通常会在重启或休眠恢复后自动关闭“移动热点”。对于习惯将电脑作为主力网络中继（例如在校园网、公司内网环境下供手机连接）的用户来说，每次开机都要手动开启热点非常极其繁琐。

**本项目利用 Windows 原生 WinRT API，通过 PowerShell 脚本在后台静默开启热点，无需人工干预。**

## ✨ 功能特点

* **🚀 原生极速**：直接调用 `Windows.Networking.NetworkOperators` API，非模拟鼠标点击，速度快且稳定。
* **🤫 静默运行**：配合启动脚本，全程后台运行，无弹窗干扰。
* **🛡️ 智能检测**：脚本会判断当前热点状态，避免重复开启。

## 🛠️ 技术原理

利用 PowerShell 的 `System.Runtime.WindowsRuntime` 互操作性，加载 Windows 10/11 的原生网络库。
1.  获取当前系统的 `InternetConnectionProfile`。
2.  创建 `TetheringManager`（热点管理器）。
3.  检测当前热点状态 (`TetheringOperationalState`)。
4.  如果未开启，则异步调用 `StartTetheringAsync` 强制开启。

## 🚀 安装与使用

### 方法一：极简安装 (推荐)

此方法利用 Windows 的“启动”文件夹机制。

1.  **下载文件**：下载本项目中的 `pondsihotspot.ps1` 和 `start_hotspot.bat` 到你的电脑（建议放在一个固定的文件夹，例如 `C:\Scripts\AutoHotspot\`，或者直接放在启动文件夹也可以）。
2.  **打开启动文件夹**：
    * 按下键盘 `Win + R`。
    * 输入 `shell:startup` 并回车。
3.  **部署脚本**：
    * **方案 A (文件在别处)**：将 `start_hotspot.bat` 的**快捷方式**放入启动文件夹。*(注意：你需要右键编辑 bat 文件，确保里面的路径指向了真实的 ps1 文件位置)*
    * **方案 B (直接放)**：直接将 `pondsihotspot.ps1` 和 `start_hotspot.bat` **两个文件**都复制到这个启动文件夹里。

**重启电脑，热点将在登录后自动开启！**

### 方法二：通过任务计划程序 (进阶)

如果你希望在不登录用户的情况下就开启热点，可以使用“任务计划程序”运行 `pondsihotspot.ps1`，触发器设置为“系统启动时”。

## ⚙️ 文件说明

* `pondsihotspot.ps1`: 核心逻辑脚本。
* `start_hotspot.bat`: 引导脚本。用于绕过 PowerShell 的执行策略限制并在后台执行。

## ❓ 常见问题

**Q: 运行闪退或提示权限不足？**
> **A:** 请确保你的 Wi-Fi 适配器驱动已安装，且 Windows 设置中的“移动热点”功能是可用的（即手动能打开）。
> 另外，部分精简版 Windows 可能阉割了 WinRT API，导致无法调用。

**Q: 脚本报错 "running scripts is disabled on this system"？**
> **A:** 这是 PowerShell 执行策略限制。请务必使用 `start_hotspot.bat` 来运行，它包含了 `-ExecutionPolicy RemoteSigned` 参数来绕过此限制。

---