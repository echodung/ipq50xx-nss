# ZWRT IPQ50xx NSS

Xiaomi/小米 CR8806 / CR8808 / CR8809（板本 M79A / M81）的 OpenWrt 固件，Qualcomm NSS 硬件加速。

简体中文 · [English](README.en.md)

介绍、特性、下载：[zwrt.us.ci](https://zwrt.us.ci) · [Releases 下载](https://github.com/jerome3389-a11y/ipq50xx-nss/releases)

> 状态：M79A 真机验证过 NSS 与双 conduit；M81 未真机验证。
>
> 上游：[kuncy7/openwrt-nss-edma](https://github.com/kuncy7/openwrt-nss-edma)

## 支持的板本

| 板本 | 设备 | 状态 |
|---|---|---|
| M79A | CR8806 / CR8808 / CR8809 | 真机验证 |
| M81 | CR8808（M81）、Redmi AX3000、Xiaomi/小米 AX3000 | 未真机验证 |
| B版 | CR881x（YT9215S） | 不支持，刷错变砖 |

认板看板本，不要只看型号：CR8808 有 M79A 和 M81 两种。

## 刷机

首次安装走 U-Boot 网页（192.168.10.1）刷 `factory.ubi`，不保留配置，先备份。升级用 LuCI 刷机页的固件更新（一键下载刷入，保留配置）或 sysupgrade 镜像；256 MB 内存小，不要在 LuCI 手动上传大镜像。分区表由 U-Boot 刷机时自动合并，不用提前准备；别走原厂 recovery。

## 出厂默认凭证

| 项目 | 默认值 |
|---|---|
| WiFi SSID | ZWRT / ZWRT_5G |
| WiFi 密码 | 12345678（WPA2） |
| Root 密码 | password |

公开默认值，刷机后请立即修改。

## 编译

底包 [kuncy7/openwrt-nss-edma](https://github.com/kuncy7/openwrt-nss-edma)（`c3po-tag-8021q`，pinned），内核 6.18，NSS 固件 12.5。手动触发或上游变动自动构建测试版（每周一检查）；`main` 出正式版，`test` 出测试版。

| 输入 | 可选值 | 默认 |
|---|---|---|
| `device` | `all` / `M79A` / `M81` | `all` |
| `firmware` | `12.5` / `12.2` | `12.5` |

## 注意事项

- 内核 flow offloading 必须关，否则 NSS 加速失效
- M79A 的 2.4G 没有 PA，弱是硬件问题；M81 才有正常 2.4G
- NSS 固件是专有二进制 blob；caldata 来自设备自己的 ART 分区

## 已知问题

上游产生、本项目不做修改的问题。严重程度：无 = 仅日志噪音；低 = 功能受限但有说明。

| 已知问题 | 严重程度 | 影响范围 |
|---|---|---|
| `hostapd: rmdir[ctrl_interface=/var/run/hostapd]: Permission denied`，netifd 建目录、hostapd 降权后删不掉 | 无 | 日志；WiFi 不受影响 |
| `procd: Got unexpected signal 1`，SIGHUP 重载信号 | 无 | 日志 |
| USB phy `supply ... not found, using dummy regulator`，上游 DTS 不声明供电 | 无 | 日志；USB 正常 |
| `gpio_button_hotplug: loading out-of-tree module taints kernel`、`nat46: module loaded`、`qca-ssdk ... INFO`，模块加载信息 | 无 | 日志 |
| `ath11k: htt event 48 not handled`，驱动未处理的事件通知 | 无 | 日志 |
| `overlayfs: null uuid detected`、`check access for rdinit=/init failed`，squashfs/initramfs 启动常规 | 无 | 日志 |
| `odhcpd: no public prefix on lan ... ra_lifetime to 0`，运营商未下发 IPv6 前缀（CGNAT）时的正确行为 | 低 | LAN 无公网 IPv6 前缀时无默认路由通告 |
| IPQ5018 上 NSS 固件 12.5 支持 Mesh 硬件加速（与 IPQ60xx/IPQ807x 不同，那两颗只有 11.4 支持） | 无 | 说明 |
| 内核 flow offloading 必须关，否则 NSS 加速失效 | 低 | 配置约束 |
| NSS 固件是专有二进制 blob，caldata 来自设备自己的 ART 分区，ART/SBL1 不可刷写 | 低 | 刷机约束 |
| 首次安装必须先刷 U-Boot 再刷 factory 镜像，原厂 web 刷不了第三方固件 | 低 | 安装流程 |
| USB 存储不支持 btrfs（ext4/vfat/exfat 正常） | 低 | USB 存储 |
| 256 MB 内存：无 sing-box、无 Adblock 管理界面，LuCI 上传固件不可靠，升级走一键更新或 U-Boot | 低 | 插件集与升级方式 |
| M81 板本未经真机验证 | 中 | CR8808/CR8809 全部功能 |
