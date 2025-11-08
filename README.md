# 批量应用安装管理器

一个基于Python的Windows应用程序批量安装管理系统，支持静默安装、智能参数检测、应用管理和智能卸载功能。

## 项目概述

### 软件用途与特点

批量应用安装管理器是一个**本地化**的软件安装管理工具，旨在帮助用户高效管理多个软件的安装过程。本软件具有以下特点：

🔒 **完全本地运行**：
- 所有数据均存储在本地，无需联网
- 不会上传任何软件包或个人信息
- 保护用户隐私，数据完全由用户控制

📦 **软件包管理**：
- 帮助用户集中管理多个软件的安装包
- 自动检测静默安装参数，简化安装过程
- 支持批量安装，提高工作效率

🎯 **智能识别与安装**：
- 自动识别常见软件的安装参数
- 支持多种打包工具（NSIS、Inno Setup、InstallShield等）
- 提供安装失败重试和回退机制

⚙️ **系统管理**：
- 管理已安装软件的卸载
- 控制开机自启动项
- 完整的安装日志记录

### 新用户指南

首次使用本软件时，请注意以下几点：

1. **软件包准备**：
   - 您需要自行准备需要安装的软件包
   - 上传的软件包仅用于方便识别、管理和安装
   - 请确保您有合法使用这些软件的授权

2. **存储建议**：
   - 建议将软件包存放在非系统盘（如D盘）
   - 避免因系统重装导致软件包丢失

3. **使用流程**：
   - 启动软件后，点击"添加应用"上传软件包
   - 软件会自动检测安装参数
   - 设置安装路径（建议非C盘）
   - 批量或单个安装软件

4. **隐私保护**：
   - 本软件不会收集或上传任何个人信息
   - 所有操作均在本地完成
   - 软件包和安装记录仅存储在您的计算机上

## 文件结构说明

### 项目文件结构

```
批量应用安装管理器/
├── 核心模块/
│   ├── app_installer.py      # 主程序入口，CLI界面
│   ├── gui_main.py           # GUI界面主程序
│   ├── database.py           # SQLite数据库操作
│   ├── logger.py             # 日志系统
│   ├── installer.py          # 安装逻辑
│   ├── uninstaller.py        # 卸载逻辑
│   ├── param_detector.py     # 参数检测
│   ├── startup_manager.py    # 开机自启管理
│   └── config.py             # 配置管理
├── 打包脚本/
│   ├── build.bat             # CLI版本打包脚本
│   ├── build_gui.bat         # GUI版本打包脚本
│   ├── build_cli.spec        # PyInstaller CLI配置
│   └── build_gui.spec        # PyInstaller GUI配置
├── 数据目录/
│   ├── data/                 # 运行时数据（自动创建）
│   │   ├── packages/         # 安装包存储
│   │   ├── logs/             # 日志文件
│   │   ├── app_manager.db    # SQLite数据库
│   │   └── config.json       # 配置文件
│   └── dist/                 # 打包输出目录
├── 文档/
│   ├── README.md             # 本文档
│   ├── GUI使用说明.md        # GUI界面使用指南
│   ├── 快速开始.md           # 快速上手指南
│   ├── 打包说明.md           # 程序打包指南
│   └── 更新日志.md           # 版本更新记录
└── 其他文件/
    ├── requirements.txt      # Python依赖
    ├── start_gui.bat         # GUI启动脚本
    └── 图标说明.txt          # 图标资源说明
```

### 核心文件说明

#### 主程序文件

1. **app_installer.py**
   - 功能：CLI命令行界面主程序
   - 作用：提供命令行接口，实现所有功能的命令行调用
   - 依赖：database.py, installer.py, logger.py等核心模块
   - 使用场景：自动化脚本、远程管理、高级用户

2. **gui_main.py**
   - 功能：GUI图形界面主程序
   - 作用：提供图形化用户界面，简化操作流程
   - 依赖：tkinter库及所有核心模块
   - 使用场景：日常使用、新手用户、可视化操作

#### 核心模块

1. **database.py**
   - 功能：SQLite数据库操作
   - 作用：管理应用信息、安装记录、配置等数据
   - 主要表：applications（应用信息）、installation_logs（安装日志）
   - 特点：轻量级、无需额外配置、支持事务

2. **installer.py**
   - 功能：软件安装逻辑
   - 作用：执行软件安装、监控安装过程、处理安装结果
   - 特点：支持多种打包工具、自动参数检测、安装回退

3. **uninstaller.py**
   - 功能：软件卸载逻辑
   - 作用：读取注册表、执行卸载命令、清理残留
   - 特点：智能识别卸载信息、支持静默卸载

4. **param_detector.py**
   - 功能：安装参数检测
   - 作用：自动识别软件安装参数、缓存参数信息
   - 特点：支持多种打包工具、本地参数库、网络查询

5. **logger.py**
   - 功能：日志系统
   - 作用：记录操作日志、错误信息、调试信息
   - 特点：多级别日志、文件轮转、格式化输出

6. **startup_manager.py**
   - 功能：开机自启管理
   - 作用：检测、禁用、删除开机自启项
   - 特点：注册表操作、自启项关联、批量管理

7. **config.py**
   - 功能：配置管理
   - 作用：读取、保存、管理用户配置
   - 特点：JSON格式、默认配置、配置验证

#### 数据目录

1. **data/** - 运行时数据目录
   - 自动创建，首次运行时生成
   - 存储所有运行时数据
   - 可通过配置文件修改位置

2. **data/packages/** - 安装包存储
   - 存放用户上传的软件安装包
   - 按应用ID组织文件结构
   - 支持大文件存储和管理

3. **data/logs/** - 日志文件目录
   - 存放操作日志和错误日志
   - 按日期自动分割日志文件
   - 支持日志级别过滤

4. **data/app_manager.db** - SQLite数据库
   - 存储应用信息和安装记录
   - 支持SQL查询和数据导出
   - 定期备份和优化

5. **data/config.json** - 配置文件
   - 存储用户配置和偏好设置
   - JSON格式，易于编辑和备份
   - 支持配置重置和恢复

#### 打包文件

1. **build.bat** - CLI版本打包脚本
   - 使用PyInstaller打包CLI版本
   - 生成单文件可执行程序
   - 包含所有依赖和资源

2. **build_gui.bat** - GUI版本打包脚本
   - 使用PyInstaller打包GUI版本
   - 生成Windows可执行程序
   - 包含图标和资源文件

3. **build_cli.spec** - PyInstaller CLI配置
   - CLI版本打包配置文件
   - 定义打包选项和依赖
   - 可自定义打包参数

4. **build_gui.spec** - PyInstaller GUI配置
   - GUI版本打包配置文件
   - 定义打包选项和依赖
   - 包含tkinter等GUI库

#### 文档文件

1. **README.md** - 主文档
   - 项目概述和使用说明
   - 安装和配置指南
   - 常见问题和解决方案

2. **GUI使用说明.md** - GUI详细说明
   - GUI界面详细介绍
   - 操作步骤和功能说明
   - 界面元素和交互说明

3. **快速开始.md** - 快速上手指南
   - 简化的安装和使用流程
   - 常见操作示例
   - 新手入门指导

4. **打包说明.md** - 程序打包指南
   - 详细打包步骤和配置
   - 常见打包问题和解决
   - 自定义打包选项

5. **更新日志.md** - 版本更新记录
   - 各版本更新内容
   - 新功能和改进
   - 已知问题和修复

#### 其他文件

1. **requirements.txt** - Python依赖
   - 列出所有Python依赖包
   - 指定版本要求
   - 用于环境安装

2. **start_gui.bat** - GUI启动脚本
   - Windows批处理启动脚本
   - 简化GUI启动过程
   - 可设置环境变量

3. **图标说明.txt** - 图标资源说明
   - 图标文件来源和许可
   - 图标使用说明
   - 替换图标指导

### 文件依赖关系

```mermaid
graph TD
    A[app_installer.py] --> B[database.py]
    A --> C[installer.py]
    A --> D[uninstaller.py]
    A --> E[logger.py]
    A --> F[param_detector.py]
    A --> G[startup_manager.py]
    A --> H[config.py]
    
    I[gui_main.py] --> B
    I --> C
    I --> D
    I --> E
    I --> F
    I --> G
    I --> H
    
    C --> F
    D --> F
    G --> B
    H --> B
    
    J[data/app_manager.db] --> B
    K[data/config.json] --> H
    L[data/logs] --> E
    M[data/packages] --> C
```

### 文件大小和性能

| 文件/目录 | 典型大小 | 性能影响 | 优化建议 |
|----------|---------|---------|---------|
| app_installer.py | ~50KB | 低 | 无需优化 |
| gui_main.py | ~150KB | 中 | 避免过多资源加载 |
| database.py | ~30KB | 低 | 定期优化数据库 |
| data/app_manager.db | ~1-5MB | 中 | 定期清理旧记录 |
| data/packages/ | 取决于软件包 | 高 | 存放在高速磁盘 |
| data/logs/ | ~1-10MB/月 | 低 | 定期清理旧日志 |

### 安全和隐私

1. **数据安全**
   - 所有数据存储在本地
   - 不会上传任何用户数据
   - 支持数据库加密（可选）

2. **隐私保护**
   - 不收集个人信息
   - 不记录软件使用习惯
   - 不联网验证授权

3. **权限控制**
   - 最小权限原则
   - 可选管理员权限
   - 明确的权限请求

### 文件备份和恢复

1. **备份策略**
   - 定期备份数据库文件
   - 备份重要配置文件
   - 保存软件包副本

2. **恢复方法**
   - 替换数据库文件
   - 恢复配置文件
   - 重新添加软件包

3. **迁移指南**
   - 完整复制程序目录
   - 调整路径配置
   - 测试功能完整性

### 核心功能

- ✅ **批量安装管理** - 一键批量安装多个应用程序
- ✅ **智能参数检测** - 自动检测静默安装参数（网络查询+本地识别）
- ✅ **路径隔离** - 为每个软件创建独立安装目录，避免混乱
- ✅ **智能卸载** - 自动读取注册表，调用官方卸载程序
- ✅ **完整日志** - 记录所有安装/卸载操作，可追溯
- ✅ **绿色软件** - 对系统零侵入，删除目录即卸载

### 技术特点

- 🎯 **自动参数检测** - 支持NSIS、Inno Setup、InstallShield等主流打包工具
- 🎯 **本地参数库** - 内置常见软件参数（Chrome、Firefox、7-Zip等）
- 🎯 **参数缓存** - 检测成功的参数自动缓存，提升效率
- 🎯 **UTF-8编码** - 完整支持中文，无乱码
- 🎯 **SQLite数据库** - 轻量级本地存储，无需额外配置
- 🎯 **双界面支持** - 提供CLI和GUI两种界面，满足不同用户需求

## 快速开始

### 系统要求

- Windows 7 及以上
- Python 3.7+ （开发环境）
- 管理员权限（安装到系统目录时需要）

### 安装方式

#### 方式1：使用Python运行（开发环境）

```bash
# 克隆或下载项目
cd list/

# 安装依赖
pip install -r requirements.txt

# 运行程序
python app_installer.py --help
```

#### 方式2：使用打包后的exe（推荐）

1. 下载打包好的 `AppInstaller.exe`
2. 将程序放在非系统保护目录（如 `D:\AppInstaller\`）
3. 首次运行会自动创建 `data/` 目录
4. 开始使用

### 界面选择

本工具提供两种界面：

#### 🎨 图形界面（GUI） - 推荐

**启动方式**：
```bash
python gui_main.py
# 或双击 start_gui.bat
```

**特点**：
- ✅ 可视化操作，无需记忆命令
- ✅ 实时进度显示和日志输出  
- ✅ 现代化美观界面
- ✅ 适合所有用户

#### ⌨️ 命令行界面（CLI）

**启动方式**：
```bash
python app_installer.py <command>
```

**特点**：
- ✅ 适合自动化脚本
- ✅ 远程操作友好
- ✅ 高级用户首选

## 功能特性

### 应用管理功能

1. **应用添加**
   - 支持单个添加和批量添加
   - 自动检测静默安装参数
   - 支持手动修改参数

2. **应用信息管理**
   - 查看应用列表和状态
   - 编辑应用信息
   - 删除应用记录

3. **路径管理**
   - 设置默认安装路径
   - 为每个应用设置独立安装路径
   - 支持相对路径和绝对路径

### 安装功能

1. **智能安装**
   - 自动检测静默参数
   - 支持多种打包工具（NSIS、Inno Setup、InstallShield等）
   - 安装失败自动回退

2. **批量安装**
   - 一键安装所有待安装应用
   - 支持选择性安装
   - 实时显示安装进度

3. **安装日志**
   - 详细记录安装过程
   - 支持按应用筛选日志
   - 提供安装状态统计

### 卸载功能

1. **智能卸载**
   - 自动读取注册表获取卸载信息
   - 优先使用静默卸载参数
   - 支持强制卸载

2. **卸载管理**
   - 查看可卸载应用列表
   - 刷新卸载状态
   - 批量卸载支持

### 高级功能

1. **开机自启管理**
   - 检测应用添加的开机自启项
   - 管理开机自启程序
   - 支持禁用和删除自启项

2. **重启管理**
   - 检测需要重启的安装
   - 支持延迟重启
   - 批量安装后统一重启

3. **参数缓存**
   - 缓存检测成功的参数
   - 提高后续安装效率
   - 支持手动管理缓存

## GUI使用说明

### 界面布局

GUI界面采用现代化设计，分为以下几个区域：

1. **菜单栏**
   - 文件：导入/导出应用列表
   - 编辑：添加/编辑/删除应用
   - 工具：刷新卸载状态/清理缓存
   - 帮助：关于/使用说明

2. **工具栏**
   - 添加应用：打开文件选择对话框添加新应用
   - 批量安装：开始批量安装所有待安装应用
   - 刷新：刷新应用状态和卸载信息
   - 设置：打开设置对话框

3. **主界面标签页**

#### 应用管理标签页

- **应用列表**：显示所有已添加的应用及其状态
- **状态列**：显示应用当前状态（待安装/已安装/失败）
- **操作按钮**：编辑/删除/安装/卸载等操作

#### 安装日志标签页

- **实时日志**：显示安装过程的实时日志
- **日志筛选**：按应用、状态筛选日志
- **导出日志**：将日志导出为文件

#### 设置标签页

- **基本设置**：默认安装路径、日志级别等
- **高级设置**：参数检测超时、重试次数等
- **界面设置**：主题、字体大小等

### 使用流程

1. **添加应用**
   - 点击"添加应用"按钮或菜单"文件→添加应用"
   - 选择安装包文件
   - 确认应用信息（名称、版本、安装参数等）
   - 点击"确定"添加到列表

2. **安装应用**
   - 在应用列表中选择要安装的应用
   - 点击"安装"按钮或右键菜单选择"安装"
   - 查看安装日志标签页了解安装进度
   - 安装完成后查看状态

3. **批量安装**
   - 点击"批量安装"按钮
   - 确认安装列表
   - 等待所有应用安装完成
   - 查看安装结果

4. **卸载应用**
   - 在应用列表中选择已安装的应用
   - 点击"卸载"按钮或右键菜单选择"卸载"
   - 确认卸载操作
   - 查看卸载结果

5. **管理开机自启**
   - 切换到"开机自启"标签页
   - 查看所有开机自启项
   - 选择要管理的自启项
   - 点击"禁用"或"删除"按钮

## CLI使用说明

### 基本命令

#### 1. 添加应用

```bash
python app_installer.py add "D:\Downloads\chrome_setup.exe"
```

程序会引导你输入：
- 软件名称
- 安装文件夹名
- 版本号（可选）

然后**自动检测静默参数**，支持手动修改。

#### 2. 查看应用列表

```bash
python app_installer.py list
```

显示所有已添加的应用及其状态。

#### 3. 安装应用

**安装单个应用：**
```bash
python app_installer.py install 1
```

**批量安装所有待安装应用：**
```bash
python app_installer.py install-all
```

#### 4. 卸载应用

**查看可卸载的应用：**
```bash
python app_installer.py uninstall-list
```

**卸载指定应用：**
```bash
python app_installer.py uninstall 1
```

**刷新卸载状态：**
```bash
python app_installer.py refresh-uninstall
```

#### 5. 路径管理

**设置默认安装路径：**
```bash
python app_installer.py set-base-path "D:\Program Files"
```

**设置单个应用路径：**
```bash
python app_installer.py set-path 1 "D:\Software"
```

#### 6. 查看日志

**查看所有日志：**
```bash
python app_installer.py logs
```

**查看特定应用日志：**
```bash
python app_installer.py logs Chrome
```

**查看状态统计：**
```bash
python app_installer.py status
```

#### 7. 编辑应用

```bash
python app_installer.py edit 1
```

可以修改安装参数。

#### 8. 删除应用

```bash
python app_installer.py remove 1
```

从数据库删除应用记录（不影响已安装的软件）。

### 高级命令

#### 开机自启管理

**查看所有开机自启项：**
```bash
python app_installer.py startup-list
```

**禁用指定自启项：**
```bash
python app_installer.py startup-disable 1
```

**删除指定自启项：**
```bash
python app_installer.py startup-remove 1
```

#### 重启管理

**检查待重启项目：**
```bash
python app_installer.py restart-pending
```

**清除重启标记：**
```bash
python app_installer.py restart-clear
```

#### 参数缓存管理

**查看参数缓存：**
```bash
python app_installer.py cache-list
```

**清除指定缓存：**
```bash
python app_installer.py cache-clear Chrome
```

**清除所有缓存：**
```bash
python app_installer.py cache-clear-all
```

## 高级功能详解

### 开机自启管理

开机自启管理功能可以帮助用户管理应用程序添加的开机自启动项：

1. **自动检测**
   - 安装前后对比检测新增自启项
   - 自动关联自启项与应用程序
   - 记录自启项详细信息（名称、路径、位置）

2. **自启项管理**
   - 禁用自启项（保留但禁用）
   - 删除自启项（彻底移除）
   - 恢复已禁用的自启项

3. **批量操作**
   - 批量禁用指定应用的自启项
   - 批量删除所有非系统自启项
   - 导出自启项列表

### 重启管理

某些软件安装后需要重启系统才能完成安装，重启管理功能提供：

1. **重启检测**
   - 检测安装程序返回的重启标志
   - 识别需要重启的安装
   - 提示用户重启需求

2. **延迟重启**
   - 批量安装时延迟重启
   - 所有安装完成后统一重启
   - 避免多次重启打扰

3. **重启状态管理**
   - 查看待重启项目列表
   - 手动清除重启标记
   - 重启前提醒用户保存工作

### 智能安装回退

智能安装回退功能提供：

1. **安装失败检测**
   - 监控安装进程返回码
   - 识别安装失败原因
   - 记录详细错误信息

2. **自动回退**
   - 安装失败时自动清理
   - 删除部分安装的文件
   - 恢复系统状态

3. **手动回退**
   - 提供手动回退选项
   - 选择性回退已安装文件
   - 保留用户需要的文件

## 参数检测原理

程序按以下优先级检测静默参数：

1. **缓存查询** - 之前检测过的软件直接使用缓存
2. **网络查询** - 查询在线参数数据库（3秒超时）
3. **本地参数库** - 匹配内置的常见软件参数
4. **打包工具识别** - 检测NSIS/Inno Setup/InstallShield
5. **文件类型** - .msi使用标准参数
6. **默认参数** - 使用通用参数 `/S`

### 支持的打包工具

- **NSIS**：检测 `/S`、`/D` 参数
- **Inno Setup**：检测 `/VERYSILENT`、`/DIR` 参数
- **InstallShield**：检测 `/s`、`/f1`、`/f2` 参数
- **MSI**：检测 `/quiet`、`/norestart` 参数
- **其他**：使用通用参数

### 本地参数库

内置常见软件的静默安装参数：

```python
KNOWN_SOFTWARE = {
    'chrome': '/silent /install',
    'firefox': '/S',
    '7-zip': '/S',
    'notepad++': '/S',
    'vlc': '/L=1033 /S',
    # 更多软件...
}
```

## 卸载检测原理

程序通过读取Windows注册表获取卸载信息：

- `HKLM\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall`
- `HKLM\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall`

优先使用 `QuietUninstallString`（静默卸载），其次 `UninstallString`（标准卸载）。

### 卸载信息获取

1. **注册表扫描**
   - 遍历所有卸载项
   - 匹配软件名称
   - 获取卸载信息

2. **卸载命令处理**
   - 优先使用静默卸载命令
   - 自动添加静默参数（如MSI的/qn）
   - 处理特殊卸载命令

3. **卸载状态跟踪**
   - 记录卸载操作
   - 更新应用状态
   - 清理相关资源

## 打包部署说明

### 打包后如何复制软件到其他电脑

本软件打包后可以轻松复制到其他电脑使用，以下是详细的复制方法和文件说明：

#### 必要文件（必须复制）

1. **主程序文件**
   - `AppInstaller.exe` - CLI版本主程序
   - `AppInstallerGUI.exe` - GUI版本主程序（推荐）
   - 这两个文件是软件的核心，至少需要其中一个

2. **数据目录结构**
   - `data/` - 数据目录（程序会自动创建）
   - `data/packages/` - 存放软件安装包
   - `data/logs/` - 存放日志文件
   - `data/app_manager.db` - SQLite数据库文件
   - `data/config.json` - 配置文件

#### 非必要文件（可选复制）

1. **辅助文件**
   - `start_gui.bat` - GUI启动脚本（Windows批处理文件）
   - `requirements.txt` - Python依赖列表（仅开发环境需要）
   - `icon.ico` - 程序图标文件

2. **文档文件**
   - `README.md` - 使用说明文档
   - `GUI使用说明.md` - GUI界面详细说明
   - `快速开始.md` - 快速上手指南

#### 复制方法

##### 方法1：带安装包复制（完整复制）

这种方法适合将软件和所有安装包一起迁移到新电脑：

1. **创建完整备份**
   ```
   复制整个文件夹，包含：
   - AppInstallerGUI.exe（主程序）
   - data/目录（包含所有安装包和数据库）
   - 文档文件（可选）
   ```

2. **复制步骤**
   - 将整个程序文件夹复制到U盘或移动硬盘
   - 在新电脑上创建目标文件夹（如`D:\AppInstaller`）
   - 将所有文件和文件夹复制到目标位置
   - 直接运行`AppInstallerGUI.exe`即可使用

3. **优点**
   - 保留所有已添加的软件和安装记录
   - 无需重新添加软件包
   - 配置和设置完全保留

4. **注意事项**
   - 确保新电脑有足够的磁盘空间
   - 某些软件可能需要重新安装（因系统环境差异）
   - 建议在新电脑上先测试单个软件安装

##### 方法2：不带安装包复制（仅程序复制）

这种方法适合只复制程序，不包含软件安装包：

1. **创建程序备份**
   ```
   只复制以下文件：
   - AppInstallerGUI.exe（主程序）
   - data/目录结构（但清空packages子目录）
   - 配置文件（可选）
   ```

2. **复制步骤**
   - 在新电脑上创建目标文件夹（如`D:\AppInstaller`）
   - 创建`data`目录及其子目录（logs、packages等）
   - 复制主程序文件到目标位置
   - 首次运行会自动创建必要的数据库和配置文件

3. **优点**
   - 复制速度快，占用空间小
   - 可以在新电脑上重新选择需要的软件
   - 避免复制不兼容的软件包

4. **后续操作**
   - 在新电脑上重新添加需要的软件包
   - 根据新电脑环境调整安装路径
   - 重新配置软件设置

#### 文件用途说明

| 文件/目录 | 用途 | 是否必要 |
|---------|------|---------|
| `AppInstallerGUI.exe` | GUI主程序，图形界面入口 | 必要 |
| `AppInstaller.exe` | CLI主程序，命令行入口 | 必要（至少一个） |
| `data/` | 数据目录，存储所有运行时数据 | 必要 |
| `data/packages/` | 存放软件安装包 | 必要（使用时） |
| `data/logs/` | 存放操作日志 | 必要 |
| `data/app_manager.db` | SQLite数据库，存储应用信息 | 必要 |
| `data/config.json` | 配置文件，存储用户设置 | 必要 |
| `start_gui.bat` | Windows批处理启动脚本 | 可选 |
| `README.md` | 使用说明文档 | 可选 |
| `icon.ico` | 程序图标 | 可选 |

#### 跨电脑使用注意事项

1. **路径问题**
   - 安装路径可能需要根据新电脑环境调整
   - 建议使用相对路径或环境变量
   - 避免使用绝对路径，特别是系统盘路径

2. **权限问题**
   - 确保目标文件夹有写入权限
   - 安装软件时可能需要管理员权限
   - 避免将程序放在系统保护目录

3. **兼容性**
   - 某些软件包可能不兼容新系统
   - 32位/64位软件包需要匹配系统架构
   - 操作系统版本差异可能影响安装

4. **性能优化**
   - 定期清理日志文件
   - 删除不需要的软件包
   - 优化数据库大小

#### 故障排除

1. **程序无法启动**
   - 检查是否缺少必要文件
   - 确认目标文件夹有写入权限
   - 尝试以管理员身份运行

2. **数据库错误**
   - 删除`data/app_manager.db`让程序重新创建
   - 检查磁盘空间是否充足
   - 确认没有其他程序占用数据库

3. **安装失败**
   - 检查软件包是否完整
   - 确认安装参数是否正确
   - 查看日志文件获取详细错误信息

### 环境准备

1. **安装Python**
   - 下载Python 3.7+
   - 添加到系统PATH
   - 验证安装：`python --version`

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **安装打包工具**
   ```bash
   pip install pyinstaller
   ```

### 打包步骤

#### CLI版本打包

1. **使用打包脚本**
   ```bash
   build.bat
   ```

2. **手动打包**
   ```bash
   pyinstaller build_cli.spec
   ```

#### GUI版本打包

1. **使用打包脚本**
   ```bash
   build_gui.bat
   ```

2. **手动打包**
   ```bash
   pyinstaller build_gui.spec
   ```

### 打包配置

#### CLI版本配置 (build_cli.spec)

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(['app_installer.py'],
             pathex=[],
             binaries=[],
             datas=[('data', 'data')],
             hiddenimports=[],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)

pyz = PYZ(a.pure, a.zipped_data,
          cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [],
          name='AppInstaller',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=True,
          icon='icon.ico')
```

#### GUI版本配置 (build_gui.spec)

```python
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(['gui_main.py'],
             pathex=[],
             binaries=[],
             datas=[('data', 'data')],
             hiddenimports=['tkinter'],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)

pyz = PYZ(a.pure, a.zipped_data,
          cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [],
          name='AppInstallerGUI',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=False,
          icon='icon.ico')
```

### 打包优化

1. **减小文件大小**
   - 使用UPX压缩
   - 排除不必要的模块
   - 清理临时文件

2. **提高启动速度**
   - 使用单文件模式
   - 优化导入顺序
   - 减少启动检查

3. **解决常见问题**
   - 添加缺失的依赖
   - 处理路径问题
   - 修复权限问题

## 常见问题

### 1. 提示"无写入权限"

**原因**：程序放在系统保护目录（如 `C:\Program Files\`）

**解决**：
- 方案1：将程序移动到非系统目录（如 `D:\AppInstaller\`）
- 方案2：右键程序，选择"以管理员身份运行"

### 2. 检测到的参数不正确

可以在添加应用时手动修改参数，或使用 `edit` 命令修改。

### 3. 安装失败

查看日志获取详细错误信息：
```bash
python app_installer.py logs
```

常见原因：
- 安装包损坏
- 参数不正确
- 权限不足
- 磁盘空间不足

### 4. 无法自动卸载

部分软件（如绿色软件、便携版）不会在注册表中注册，无法自动卸载，需要手动删除。

### 5. GUI界面启动失败

**可能原因**：
- 缺少tkinter模块
- 显示器DPI设置问题
- 权限不足

**解决方法**：
```bash
# 安装tkinter
pip install tk

# 或使用完整版Python安装包
```

## 开发说明

### 模块说明

- `app_installer.py` - 主程序入口，CLI界面
- `gui_main.py` - GUI界面主程序
- `database.py` - SQLite数据库操作
- `logger.py` - 日志系统
- `installer.py` - 安装逻辑
- `uninstaller.py` - 卸载逻辑
- `param_detector.py` - 参数检测
- `startup_manager.py` - 开机自启管理
- `config.py` - 配置管理

### 添加新的软件参数

编辑 `param_detector.py`，在 `KNOWN_SOFTWARE` 字典中添加：

```python
KNOWN_SOFTWARE = {
    'your_software': '/silent /install',
    # ...
}
```

### 扩展功能

1. **添加新的打包工具支持**
   - 在 `param_detector.py` 中添加检测逻辑
   - 更新参数映射表
   - 添加测试用例

2. **添加新的卸载方式**
   - 在 `uninstaller.py` 中添加卸载逻辑
   - 处理特殊卸载命令
   - 更新卸载状态跟踪

3. **扩展GUI功能**
   - 添加新的标签页
   - 实现新的操作界面
   - 更新事件处理

## 更新日志

### v1.0.0 (2025-11-04)

#### 新增功能
- ✨ 初始版本发布
- ✅ 支持批量安装管理
- ✅ 智能参数检测
- ✅ 智能卸载功能
- ✅ 完整日志系统
- ✅ GUI界面支持
- ✅ 开机自启管理
- ✅ 重启管理功能
- ✅ 智能安装回退

#### 性能优化
- 🚀 优化参数检测速度
- 🚀 改进批量安装效率
- 🚀 减少内存占用
- 🚀 提升界面响应速度

#### 文档完善
- 📝 完善使用文档
- 📝 添加开发指南
- 📝 更新API文档
- 📝 补充常见问题

#### 工具脚本
- 🔧 添加打包脚本
- 🔧 优化启动脚本
- 🔧 完善配置文件
- 🔧 添加辅助工具

#### 未来计划
- 📋 支持更多打包工具
- 📋 添加在线参数库
- 📋 实现云端同步
- 📋 支持插件系统
- 📋 添加多语言支持

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request！

### 贡献指南

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开 Pull Request

### 代码规范

- 遵循PEP 8编码规范
- 添加必要的注释
- 编写单元测试
- 更新相关文档

## 联系方式

如有问题或建议，请通过以下方式联系：

- 提交Issue：[GitHub Issues](https://github.com/yourusername/app-installer/issues)
- 邮件：your.email@example.com

---

感谢使用批量应用安装管理器！

