# 菲菲 Android 平板版尝试总结

日期：2026-08-01

## 原目标

将现有 Python + PySide6 的 Windows 桌面宠物改造成可侧载安装的 Android 平板应用。计划使用 Flutter 重写移动端界面，保留菲菲动画、DeepSeek 流式聊天、停止回答、角色设定和本地设置。

## 已完成的准备工作

- 阅读并梳理了根目录的 `README.md`、`AI-PET.md`、`CHANGELOG.md`、`main.py`、现有源码、测试和历史设计文档。
- 确认 Windows 版依赖透明置顶窗口、系统托盘、Windows 开机启动和 PyInstaller，无法直接打包成 Android 应用。
- 确定过 Android 普通 App、个人及少量测试用户、Flutter、包名 `com.aifeifei.pad` 等早期方案。
- 为 Flutter 方案复制了三组动画和图标，起草了核心行为测试、Android 构建说明、安装说明和隐私说明。
- 尝试安装 Flutter 3.44.8 工具链，但没有安装 Android Studio、Android SDK、ADB 或 JDK 17，也没有生成 Android APK。

## 遇到的问题

1. 本机最初没有 Flutter、Dart、Android SDK、ADB 和可用的现代 JDK，只有旧 Java 8。
2. Flutter 官方 Windows 完整 SDK 压缩包约 1.90 GB，在当前网络速度下下载成本过高。
3. 改用 Flutter GitHub 源码归档后，仍需额外下载匹配的 Dart/Engine 构建缓存；仅有源码归档不能直接运行 Flutter 工具。
4. GitHub 增量抓取在当前连接环境中多次长时间无进展。
5. 即便完成 Flutter，仍需继续安装 JDK 17、Android SDK 和构建组件，整体空间、时间和后续维护成本与“让移动用户方便使用”的目标不匹配。
6. 当前根目录不是有效 Git 仓库，不能直接使用既有提交历史或工作树流程。

## 中止时的实际进度

- 没有写出 Flutter 生产源码。
- 没有生成标准 Android Gradle 工程。
- 没有运行 Flutter 单元测试、Widget 测试或静态分析。
- 没有创建签名 keystore。
- 没有构建 Debug 或 Release APK。
- 没有安装任何系统级 Android 开发软件。
- `pad/.tooling/flutter` 是唯一占用较大的临时工具目录，约 758.69 MB。

## 清理决定

- 停止 Android/Flutter 方案，不再继续下载或安装移动开发工具链。
- 删除 `pad/.tooling/`、Android/Flutter 配置、测试草稿、复制资源和旧构建文档。
- 保留本总结文件作为历史记录。
- 网站源码另建在根目录 `web/`，不与本归档目录混合。

## 新方向

将菲菲制作成移动端响应式网页，少量熟人通过浏览器直接互动。代码存放在 GitHub 仓库，但最终访问入口必须在中国大陆无需翻墙即可使用。每位用户填写自己的 DeepSeek API Key；Key 不写入仓库，也不由站点所有者统一承担调用费用。由于静态托管不能安全执行 API 代理，网页部署将配套选择中国大陆可访问、带免费额度的边缘函数或云函数服务。
