# ZWRT IPQ50xx NSS

Xiaomi/小米 CR8806 / CR8808 / CR8809（板本 M79A / M81）的 OpenWrt 固件，Qualcomm NSS 硬件加速。

简体中文 · [English](README.en.md)

介绍、特性、下载：[zwrt.us.ci](https://zwrt.us.ci) · [Releases 下载](https://github.com/jerome3389-a11y/ipq50xx-nss/releases)

> 状态：最新正式版 #54（2026-12-14 发布）。M79A 真机验证过 NSS 与双 conduit；M81 未真机验证。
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

首次安装和升级都走 U-Boot 网页（192.168.10.1）刷 `factory.ubi`。不提供 LuCI 升级：256 MB 内存太小，上传镜像不稳定。刷机不保留配置，先备份再刷。分区表由 U-Boot 刷机时自动合并，不用提前准备；别走原厂 recovery。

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

## 已知日志信息（无害，上游产生）

以下日志来自上游内核、驱动或服务本身，不影响功能，本项目不做修改：

- `hostapd: rmdir[ctrl_interface=/var/run/hostapd]: Permission denied`：netifd 建目录、hostapd 降权后删不掉，WiFi 不受影响
- `procd: Got unexpected signal 1`：SIGHUP 重载信号，正常机制
- USB phy `supply ... not found, using dummy regulator`：上游 DTS 不声明供电，驱动用虚拟稳压器，USB 正常
- `gpio_button_hotplug: loading out-of-tree module taints kernel`、`nat46: module loaded`、`qca-ssdk ... INFO`：模块加载信息
- `ath11k: htt event 48 not handled`：驱动未处理的事件通知
- `overlayfs: null uuid detected`、`check access for rdinit=/init failed`：squashfs/initramfs 启动常规
- `odhcpd: no public prefix on lan ... ra_lifetime to 0`：运营商未下发 IPv6 前缀（CGNAT）时的正确行为
