# ASUS TUF Gaming F15 FX507VV · macOS Tahoe 实验归档

这是 FX507VV 真机 Hackintosh 项目的最终记录，归档于 2026-12-01。项目在 Tahoe 桌面、AX201 Wi-Fi 和 RTX 4060 Metal 3 实测通过后结束。触控板只做到定位原因和验证候选配置，未做裸机验收。

| 硬件 | 实测机规格 |
|---|---|
| 机型与固件 | ASUS TUF Gaming F15 FX507VV（天选 4 同系列），BIOS 329 |
| CPU 与内存 | Core i7-13700H，6 P 核 + 8 E 核，20 线程，16 GB DDR5 |
| 显示 | Intel iGPU `8086:A7A0`，RTX 4060 Laptop `10DE:28E0`、AD107、8 GB、PCIe x8。最终测试使用独显直连 |
| 内屏 | NE156FHM-NX6，1920×1080，面板标称 144 Hz，macOS 实测 60 Hz |
| 网络 | AX201 `8086:51F1`，Realtek PCIe GbE |
| 输入 | `ASUP1205` / `PNP0C50` I2C-HID 触控板，HID VID `093A`，外接 USB 鼠标可用 |
| 音频 | Realtek ALC256，Intel `8086:51CA`；NVIDIA HDMI/DP 音频为独立控制器 |
| 启动与系统盘 | 原 8 GB USB 上 OpenCore 1.0.8 DEBUG，Tahoe 装于 Netac 512 GB 外接 SSD 的 APFS 分区 |

这些配置记录只对应这台机的硬件和固件组合。即使型号相同，也应复查无线网卡、触控板和 USB 映射。

| 阶段 | 结果 |
|---|---|
| `B-CLEAN` | Tahoe Recovery 26.6.2（25G83）越过 `EXITBS:START`，进入 Recovery GUI |
| `B-WIFI` | Tahoe 专用 AirportItlwm 2.4.0 alpha（`738d4c6`），AX201 Recovery 联网安装。Tahoe 26.7.1（25G241）桌面和 Wi-Fi 实测通过 |
| `C1b-PREP` | NVIDIA 安装和救援使用。保留 IONDRVSupport，通过 `-nvoff` 暂停 NVIDIA 接管 |
| `C1b-GPU` | **GPU PASS**。NullMoth 2.6.2、Metal 3、8 GB、内屏正确识别为 Internal，用户实测桌面绘制改善 |
| `C2-Touchpad` | 只有静态验证。配套替换 VoodooI2C 与 VoodooI2CHID，配置与 C1b-GPU 相同，候选通过 `ocvalidate`。未部署或实机验证 |

仍有内屏 60 Hz、`nvmtl-mesa` shader cache 权限报错，以及偶发 `system_profiler` Metal 属性告警。有线网卡驱动加载并枚举过接口，缺少可用 RJ45 DHCP 测试条件。蓝牙固件、内置音频、睡眠、重启稳定性及 144 Hz 未完成验收。iPhone USB 网络曾枚举为 NCM，但未获得 DHCP，安装最终使用 AX201 Wi-Fi。

## 重建 EFI

本仓库存放脱敏后的五套 `config.plist`、机型专用 SSDT 的 AML 和 ASL、UTBMap、固定依赖 URL 及 SHA-256。`efi-lock.json` 还记录各阶段 EFI 内每个文件的哈希。Apple Recovery、磁盘镜像、驱动压缩包、原始日志及机器识别凭据均未收入仓库。EFI 配置中序列号、MLB、ROM 和 SystemUUID 已留空或置零。使用前应填写自己生成的 SMBIOS 标识，型号保持 `MacBookPro16,2`。

使用 Python 3.10 或更新版本，指定一个尚不存在的输出目录。构建仅下载固定依赖并写出 EFI 文件，不挂载或修改任何启动盘。

```sh
python rebuild.py B-WIFI ./fx507vv-wifi
python rebuild.py C1b-GPU ./fx507vv-gpu
```

重新安装时用 `B-WIFI` 作为 Recovery 基线。Recovery 由 [OpenCore 1.0.8 附带的 macrecovery.py](https://github.com/acidanthera/OpenCorePkg/tree/1.0.8/Utilities/macrecovery) 从 Apple 获取，服务端提供的版本随时间变化。`C1b-GPU` 排除基础显示驱动，适用于系统端 NVIDIA 驱动已按固定版本安装的独显直连测试。请用同版本的 `ocvalidate` 再核对重建配置。

GPU 驱动包的发布地址与摘要见 `system-driver.json`。系统端使用 `/Library/Extensions` 中的四个 NVIDIA kext、`/Library/GPUBundles` 中的 Metal 组件、固件目录及 AuxKC。安装和回退按 [NullMoth 2.6.2 的固定版本说明](https://github.com/nullmoth/nvidia-macos-driver/blob/v2.6.2/README.md)进行。GPU 测试阶段降低了 SIP/AMFI 限制。在回退时先用 `C1b-PREP` 进入系统并卸载驱动，再恢复 `B-WIFI` 和原安全设置。

更多驱动定位、触控板未解决的原因和关键 EFI 配置见 [实测记录](notes.md)。第三方组件的许可证和源代码见各依赖原仓库。
