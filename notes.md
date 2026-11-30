# FX507VV 实测记录

## OpenCore 与启动

Recovery 曾在 `EXITBS:START` 停滞。`B-CLEAN` 保留了最终通过的 CPU spoof、TSC、CPU 拓扑、ACPI 和内存交接组合。这个实验没有单独证明某个 quirk 是根因。`profiles/B-CLEAN.plist` 记录完整设置，包括 `SetupVirtualMap=False`，并配套 `OpenRuntime.efi`、`HfsPlus.efi`、`apfs_aligned.efi`。USB 映射以 `machine/EFI/OC/Kexts/UTBMap.kext` 为准。AX201 蓝牙设备 `8087:0026` 在 XHCI HS10，映射为内部端口。

## Wi-Fi 与 GPU

Tahoe 版 AirportItlwm 在 Darwin 25.x 加载，HE 未强行开启。已知成功配置没有附加 legacy Wi-Fi root patch。RealtekRTL8111 在 EFI 中的 bundle 版本为 3.0.4，来源资产名为 `RealtekRTL8111-V3.0.0.zip`，可按 `efi-lock.json` 的文件哈希复核。

打开 ASUS Ultimate/独显直连后，macOS 的在线屏幕由 Intel IGPU 分支迁到 RTX `PEG1/GFX0`。最初仍走固件显示缓冲区，系统概览只显示约 8 MB。安装 NullMoth 2.6.2 后，用户看到 `NVMTL over NVIDIA GeForce RTX 4060 Laptop GPU (NVK AD107-B)`、Metal 3 和完整 8 GB 显存。驱动包提供 Tahoe 专用 NVAccel，另用 NVRM、NVRMFB、NVRMAGDC。

GPU 配置加载 AMFIPass 1.4.1，`csr-active-config=430A0000`，`SecureBootModel=Disabled`，保留现有 WhateverGreen，并加入 `gfxrst=4`。启动参数及 `NVRAM.Delete` 均在 `profiles/C1b-GPU.plist`。安装阶段使用 `C1b-PREP`，GPU 测试阶段才屏蔽 `com.apple.iokit.IONDRVSupport`。GPU 实测由机主确认，系统端 AuxKC 安装检查通过。归档没有保存安装卷或成功运行后的 AuxKC 镜像。

## 触控板与剩余驱动

Windows 枚举和 DSDT 都将触控板定位到 `\_SB.PC00.I2C0.TPD0`，父控制器 `8086:51E8`，PCI `00:15.0`。旁边的 `I2C1` 为 `8086:51E9`。`TPD0` 的实际 HID/CID 是 `ASUP1205` / `PNP0C50`，Windows 使用 `hidi2c`。GPI0 HID 为 `INTC1055`，与 TPD0 均枚举为 `_STA=15`。

官方旧标签 v2.9.1 的产物不匹配 `51E8/51E9`，控制器没有绑定。同时 GPIO personality 指向 `VoodooGPIOTigerLakeLP`，旧二进制没有这个类，日志出现 `Couldn't alloc class "VoodooGPIOTigerLakeLP"`。固件已经动态提供 GPIO 描述，本轮没有新增设备 `_STA`、`_OSI` 或 pinning 补丁。

C2 固定使用 [VoodooI2C `6be653a` 的 Dortania CI 构建](https://github.com/dortania/build-repo/releases/tag/VoodooI2C-6be653a)。静态检查核实了这两个匹配项及 GPIO 实现。只替换两个配套 bundle 中共 10 个文件，保留现有 `-vi2c-force-polling`，其余 EFI 文件逐字节一致。需要在真机验证控制器绑定、GPIO、I2C-HID 与手势，项目在这一步之前结束。

AX201 蓝牙只确认了 USB 枚举，未安装 Intel 固件链。ALC256 由 Windows 硬件 ID 确认，Tahoe 侧音频未适配。保留这两个状态作为后续研究资料。
