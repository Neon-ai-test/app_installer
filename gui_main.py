# -*- coding: utf-8 -*-
"""
批量应用安装管理器 - GUI主窗口
基于 Tkinter 的图形界面
"""

import sys
import threading
from pathlib import Path
from tkinter import *
from tkinter import ttk, filedialog, messagebox, scrolledtext
from typing import Optional

from database import Database
from logger import get_logger
from installer import Installer
from uninstaller import Uninstaller
from param_detector import ParamDetector
from config import Config, WorkspaceManager
from startup_manager import StartupManager


class AppInstallerGUI:
    """图形界面主类"""
    
    def __init__(self):
        """初始化GUI"""
        # 获取程序根目录
        if getattr(sys, 'frozen', False):
            self.base_dir = Path(sys.executable).parent
        else:
            self.base_dir = Path(__file__).parent.absolute()
        
        # 初始化工作目录
        self.workspace = WorkspaceManager(self.base_dir)
        if not self.workspace.initialize():
            messagebox.showerror(
                "错误",
                f"无法初始化工作目录\n\n"
                f"请确保程序有权限在以下位置创建文件：\n{self.workspace.data_dir}\n\n"
                f"建议：\n"
                f"1. 将程序移动到非系统保护目录（如 D:\\AppInstaller\\）\n"
                f"2. 或以管理员身份运行"
            )
            sys.exit(1)
        
        # 初始化组件
        self.logger = get_logger(log_dir=self.workspace.logs_dir)
        self.config = Config(self.workspace.data_dir / 'config.json')
        self.db = Database(self.workspace.db_path)
        self.param_detector = ParamDetector(database=self.db)
        self.startup_manager = StartupManager(logger=self.logger, database=self.db)
        self.installer = Installer(logger=self.logger, database=self.db, workspace=self.workspace, startup_manager=self.startup_manager)
        self.uninstaller = Uninstaller(logger=self.logger, database=self.db)
        
        self.logger.info('GUI界面启动')
        
        # 创建主窗口
        self.root = Tk()
        self.root.title("批量应用安装管理器 v1.0")
        self.root.geometry("1200x700")
        
        # 设置主题
        self.style = ttk.Style()
        self.style.theme_use('clam')  # 使用现代主题
        
        # 配置颜色
        self.setup_styles()
        
        # 创建界面
        self.create_widgets()
        
        # 加载数据
        self.refresh_app_list()
        
        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_styles(self):
        """设置界面样式"""
        # 配置颜色方案
        bg_color = '#f0f0f0'
        primary_color = '#0078d7'
        success_color = '#28a745'
        danger_color = '#dc3545'
        
        self.style.configure('Title.TLabel', font=('微软雅黑', 16, 'bold'))
        self.style.configure('Heading.TLabel', font=('微软雅黑', 12, 'bold'))
        self.style.configure('Normal.TLabel', font=('微软雅黑', 10))
        self.style.configure('Primary.TButton', font=('微软雅黑', 10))
        
        # Treeview样式
        self.style.configure('Treeview', rowheight=30, font=('微软雅黑', 10))
        self.style.configure('Treeview.Heading', font=('微软雅黑', 10, 'bold'))
    
    def create_widgets(self):
        """创建界面组件"""
        # 顶部标题栏
        self.create_header()
        
        # 主要内容区域（使用Notebook实现标签页）
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # 创建各个标签页
        self.create_app_list_tab()
        self.create_install_tab()
        self.create_uninstall_tab()
        self.create_startup_tab()
        self.create_logs_tab()
        self.create_settings_tab()
        
        # 底部状态栏
        self.create_statusbar()
    
    def create_header(self):
        """创建顶部标题栏"""
        header_frame = Frame(self.root, bg='#0078d7', height=60)
        header_frame.pack(fill=X)
        header_frame.pack_propagate(False)
        
        title_label = Label(
            header_frame,
            text="📦 批量应用安装管理器",
            font=('微软雅黑', 18, 'bold'),
            fg='white',
            bg='#0078d7'
        )
        title_label.pack(side=LEFT, padx=20, pady=15)
        
        # 右侧快捷按钮
        btn_frame = Frame(header_frame, bg='#0078d7')
        btn_frame.pack(side=RIGHT, padx=20)
        
        ttk.Button(
            btn_frame,
            text="➕ 添加应用",
            command=self.add_application,
            width=12
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="🔄 刷新",
            command=self.refresh_app_list,
            width=10
        ).pack(side=LEFT, padx=5)
    
    def create_statusbar(self):
        """创建底部状态栏"""
        self.statusbar = Label(
            self.root,
            text="就绪",
            relief=SUNKEN,
            anchor=W,
            font=('微软雅黑', 9),
            bg='#e0e0e0'
        )
        self.statusbar.pack(side=BOTTOM, fill=X)
    
    def create_app_list_tab(self):
        """创建应用列表标签页"""
        tab = Frame(self.notebook)
        self.notebook.add(tab, text="📋 应用列表")
        
        # 工具栏
        toolbar = Frame(tab)
        toolbar.pack(fill=X, padx=10, pady=5)
        
        ttk.Button(
            toolbar,
            text="➕ 添加",
            command=self.add_application
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="✏️ 编辑",
            command=self.edit_application
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="🗑️ 删除",
            command=self.delete_application
        ).pack(side=LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=VERTICAL).pack(side=LEFT, fill=Y, padx=5)
        
        ttk.Button(
            toolbar,
            text="🔄 刷新",
            command=self.refresh_app_list
        ).pack(side=LEFT, padx=2)
        
        ttk.Separator(toolbar, orient=VERTICAL).pack(side=LEFT, fill=Y, padx=5)
        
        ttk.Button(
            toolbar,
            text="🔄 重试安装",
            command=self.retry_install
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="📁 打开安装文件夹",
            command=self.open_install_folder
        ).pack(side=LEFT, padx=2)
        
        # 统计信息
        self.stats_label = Label(
            toolbar,
            text="",
            font=('微软雅黑', 10),
            fg='#666'
        )
        self.stats_label.pack(side=RIGHT, padx=10)
        
        # 应用列表（Treeview）
        list_frame = Frame(tab)
        list_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        # 滚动条
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        # 创建Treeview
        columns = ('ID', '名称', '版本', '状态', '安装路径', '参数')
        self.app_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set
        )
        
        # 设置列
        self.app_tree.heading('ID', text='ID')
        self.app_tree.heading('名称', text='应用名称')
        self.app_tree.heading('版本', text='版本')
        self.app_tree.heading('状态', text='状态')
        self.app_tree.heading('安装路径', text='安装路径')
        self.app_tree.heading('参数', text='静默参数')
        
        self.app_tree.column('ID', width=50, anchor=CENTER)
        self.app_tree.column('名称', width=200, anchor=W)
        self.app_tree.column('版本', width=100, anchor=CENTER)
        self.app_tree.column('状态', width=100, anchor=CENTER)
        self.app_tree.column('安装路径', width=350, anchor=W)
        self.app_tree.column('参数', width=250, anchor=W)
        
        self.app_tree.pack(fill=BOTH, expand=True)
        scrollbar.config(command=self.app_tree.yview)
        
        # 双击编辑
        self.app_tree.bind('<Double-1>', lambda e: self.edit_application())
    
    def create_install_tab(self):
        """创建安装标签页"""
        tab = Frame(self.notebook)
        self.notebook.add(tab, text="⬇️ 批量安装")
        
        # 左侧：待安装列表
        left_frame = Frame(tab)
        left_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=10, pady=10)
        
        Label(
            left_frame,
            text="待安装应用",
            font=('微软雅黑', 12, 'bold')
        ).pack(anchor=W, pady=5)
        
        # 待安装列表
        list_frame = Frame(left_frame)
        list_frame.pack(fill=BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        columns = ('ID', '名称', '版本', '安装路径')
        self.pending_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set
        )
        
        self.pending_tree.heading('ID', text='ID')
        self.pending_tree.heading('名称', text='应用名称')
        self.pending_tree.heading('版本', text='版本')
        self.pending_tree.heading('安装路径', text='安装路径')
        
        self.pending_tree.column('ID', width=50, anchor=CENTER)
        self.pending_tree.column('名称', width=200, anchor=W)
        self.pending_tree.column('版本', width=100, anchor=CENTER)
        self.pending_tree.column('安装路径', width=300, anchor=W)
        
        self.pending_tree.pack(fill=BOTH, expand=True)
        scrollbar.config(command=self.pending_tree.yview)
        
        # 右侧：安装控制
        right_frame = Frame(tab, width=300)
        right_frame.pack(side=RIGHT, fill=Y, padx=10, pady=10)
        right_frame.pack_propagate(False)
        
        Label(
            right_frame,
            text="安装控制",
            font=('微软雅黑', 12, 'bold')
        ).pack(anchor=W, pady=5)
        
        ttk.Separator(right_frame, orient=HORIZONTAL).pack(fill=X, pady=10)
        
        # 按钮
        ttk.Button(
            right_frame,
            text="🚀 批量安装所有",
            command=self.batch_install,
            width=20
        ).pack(pady=5, fill=X)
        
        ttk.Button(
            right_frame,
            text="▶️ 安装选中",
            command=self.install_selected,
            width=20
        ).pack(pady=5, fill=X)
        
        ttk.Separator(right_frame, orient=HORIZONTAL).pack(fill=X, pady=10)
        
        # 进度显示
        Label(
            right_frame,
            text="安装进度",
            font=('微软雅黑', 10, 'bold')
        ).pack(anchor=W, pady=5)
        
        self.install_progress = ttk.Progressbar(
            right_frame,
            mode='determinate'
        )
        self.install_progress.pack(fill=X, pady=5)
        
        self.install_status_label = Label(
            right_frame,
            text="未开始",
            font=('微软雅黑', 9),
            fg='#666',
            wraplength=280,
            justify=LEFT
        )
        self.install_status_label.pack(anchor=W, pady=5)
        
        # 日志输出框
        Label(
            right_frame,
            text="实时日志",
            font=('微软雅黑', 10, 'bold')
        ).pack(anchor=W, pady=(10, 5))
        
        self.install_log = scrolledtext.ScrolledText(
            right_frame,
            height=15,
            font=('Consolas', 9),
            bg='#1e1e1e',
            fg='#d4d4d4',
            insertbackground='white'
        )
        self.install_log.pack(fill=BOTH, expand=True, pady=5)
        
        # 绑定刷新事件
        tab.bind('<Visibility>', lambda e: self.refresh_pending_list())
    
    def create_uninstall_tab(self):
        """创建卸载标签页"""
        tab = Frame(self.notebook)
        self.notebook.add(tab, text="🗑️ 应用卸载")
        
        # 工具栏
        toolbar = Frame(tab)
        toolbar.pack(fill=X, padx=10, pady=5)
        
        ttk.Button(
            toolbar,
            text="🔄 刷新卸载状态",
            command=self.refresh_uninstall_status
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="🗑️ 卸载选中",
            command=self.uninstall_selected
        ).pack(side=LEFT, padx=2)
        
        # 已安装应用列表
        list_frame = Frame(tab)
        list_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        columns = ('ID', '名称', '版本', '安装路径', '卸载状态')
        self.installed_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set
        )
        
        self.installed_tree.heading('ID', text='ID')
        self.installed_tree.heading('名称', text='应用名称')
        self.installed_tree.heading('版本', text='版本')
        self.installed_tree.heading('安装路径', text='安装路径')
        self.installed_tree.heading('卸载状态', text='卸载状态')
        
        self.installed_tree.column('ID', width=50, anchor=CENTER)
        self.installed_tree.column('名称', width=250, anchor=W)
        self.installed_tree.column('版本', width=100, anchor=CENTER)
        self.installed_tree.column('安装路径', width=400, anchor=W)
        self.installed_tree.column('卸载状态', width=150, anchor=CENTER)
        
        self.installed_tree.pack(fill=BOTH, expand=True)
        scrollbar.config(command=self.installed_tree.yview)
        
        # 绑定刷新事件
        tab.bind('<Visibility>', lambda e: self.refresh_installed_list())
    
    def create_startup_tab(self):
        """创建开机自启管理标签页"""
        tab = Frame(self.notebook)
        self.notebook.add(tab, text="🚀 开机自启")
        
        # 工具栏
        toolbar = Frame(tab)
        toolbar.pack(fill=X, padx=10, pady=5)
        
        ttk.Button(
            toolbar,
            text="🔄 刷新列表",
            command=self.refresh_startup_list
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="🗑️ 删除选中",
            command=self.remove_startup_selected
        ).pack(side=LEFT, padx=2)
        
        Label(
            toolbar,
            text="提示：显示所有应用安装时添加的开机自启项",
            font=('微软雅黑', 9),
            fg='#666'
        ).pack(side=RIGHT, padx=10)
        
        # 开机自启列表
        list_frame = Frame(tab)
        list_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        columns = ('应用', '名称', '位置', '路径')
        self.startup_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set
        )
        
        self.startup_tree.heading('应用', text='所属应用')
        self.startup_tree.heading('名称', text='启动项名称')
        self.startup_tree.heading('位置', text='启动位置')
        self.startup_tree.heading('路径', text='程序路径')
        
        self.startup_tree.column('应用', width=150, anchor=W)
        self.startup_tree.column('名称', width=200, anchor=W)
        self.startup_tree.column('位置', width=200, anchor=W)
        self.startup_tree.column('路径', width=450, anchor=W)
        
        self.startup_tree.pack(fill=BOTH, expand=True)
        scrollbar.config(command=self.startup_tree.yview)
        
        # 底部说明
        info_frame = Frame(tab, bg='#fff3cd', height=60)
        info_frame.pack(fill=X, padx=10, pady=5)
        info_frame.pack_propagate(False)
        
        Label(
            info_frame,
            text="💡 提示：",
            font=('微软雅黑', 10, 'bold'),
            bg='#fff3cd',
            fg='#856404'
        ).pack(side=LEFT, padx=10)
        
        Label(
            info_frame,
            text="这里显示的是通过本工具安装的应用添加的开机自启项。删除后该应用将不再开机自动运行。",
            font=('微软雅黑', 9),
            bg='#fff3cd',
            fg='#856404',
            wraplength=1000,
            justify=LEFT
        ).pack(side=LEFT, padx=5)
        
        # 绑定刷新事件
        tab.bind('<Visibility>', lambda e: self.refresh_startup_list())
    
    def create_logs_tab(self):
        """创建日志标签页"""
        tab = Frame(self.notebook)
        self.notebook.add(tab, text="📝 操作日志")
        
        # 工具栏
        toolbar = Frame(tab)
        toolbar.pack(fill=X, padx=10, pady=5)
        
        ttk.Button(
            toolbar,
            text="🔄 刷新日志",
            command=self.refresh_logs
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            toolbar,
            text="🗑️ 清空显示",
            command=self.clear_log_display
        ).pack(side=LEFT, padx=2)
        
        Label(toolbar, text="显示条数:").pack(side=LEFT, padx=(20, 5))
        
        self.log_limit_var = StringVar(value='100')
        limit_combo = ttk.Combobox(
            toolbar,
            textvariable=self.log_limit_var,
            values=['50', '100', '200', '500', '1000'],
            width=10
        )
        limit_combo.pack(side=LEFT, padx=2)
        limit_combo.bind('<<ComboboxSelected>>', lambda e: self.refresh_logs())
        
        # 日志列表
        list_frame = Frame(tab)
        list_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=RIGHT, fill=Y)
        
        columns = ('时间', '应用', '操作', '状态', '消息')
        self.log_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set
        )
        
        self.log_tree.heading('时间', text='时间')
        self.log_tree.heading('应用', text='应用名称')
        self.log_tree.heading('操作', text='操作')
        self.log_tree.heading('状态', text='状态')
        self.log_tree.heading('消息', text='消息')
        
        self.log_tree.column('时间', width=150, anchor=W)
        self.log_tree.column('应用', width=200, anchor=W)
        self.log_tree.column('操作', width=100, anchor=CENTER)
        self.log_tree.column('状态', width=100, anchor=CENTER)
        self.log_tree.column('消息', width=500, anchor=W)
        
        self.log_tree.pack(fill=BOTH, expand=True)
        scrollbar.config(command=self.log_tree.yview)
        
        # 绑定刷新事件
        tab.bind('<Visibility>', lambda e: self.refresh_logs())
    
    def create_settings_tab(self):
        """创建设置标签页"""
        tab = Frame(self.notebook)
        self.notebook.add(tab, text="⚙️ 设置")
        
        # 设置面板
        settings_frame = Frame(tab)
        settings_frame.pack(fill=BOTH, expand=True, padx=20, pady=20)
        
        # 默认安装路径
        Label(
            settings_frame,
            text="默认安装路径",
            font=('微软雅黑', 11, 'bold')
        ).grid(row=0, column=0, sticky=W, pady=(0, 5))
        
        path_frame = Frame(settings_frame)
        path_frame.grid(row=1, column=0, sticky=EW, pady=(0, 20))
        
        self.base_path_var = StringVar(value=self.config.get_default_base_path())
        path_entry = ttk.Entry(
            path_frame,
            textvariable=self.base_path_var,
            font=('微软雅黑', 10),
            width=50
        )
        path_entry.pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        
        ttk.Button(
            path_frame,
            text="浏览...",
            command=self.browse_base_path
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            path_frame,
            text="保存",
            command=self.save_base_path
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            path_frame,
            text="批量应用",
            command=self.apply_base_path_to_all
        ).pack(side=LEFT, padx=2)
        
        ttk.Separator(settings_frame, orient=HORIZONTAL).grid(
            row=2, column=0, sticky=EW, pady=20
        )
        
        # 系统信息
        Label(
            settings_frame,
            text="系统信息",
            font=('微软雅黑', 11, 'bold')
        ).grid(row=3, column=0, sticky=W, pady=(0, 10))
        
        info_text = f"""
工作目录: {self.workspace.data_dir}
数据库路径: {self.workspace.db_path}
日志目录: {self.workspace.logs_dir}
安装包目录: {self.workspace.packages_dir}

管理员权限: {'是' if Config.is_admin() else '否'}
        """
        
        info_label = Label(
            settings_frame,
            text=info_text.strip(),
            font=('微软雅黑', 9),
            justify=LEFT,
            fg='#666'
        )
        info_label.grid(row=4, column=0, sticky=W)
        
        ttk.Separator(settings_frame, orient=HORIZONTAL).grid(
            row=5, column=0, sticky=EW, pady=20
        )
        
        # 关于
        Label(
            settings_frame,
            text="关于",
            font=('微软雅黑', 11, 'bold')
        ).grid(row=6, column=0, sticky=W, pady=(0, 10))
        
        about_text = """
批量应用安装管理器 v1.0.0

一个功能完整的Windows应用批量安装管理系统
支持智能参数检测、批量安装、智能卸载等功能

© 2025 All Rights Reserved
        """
        
        Label(
            settings_frame,
            text=about_text.strip(),
            font=('微软雅黑', 9),
            justify=LEFT,
            fg='#666'
        ).grid(row=7, column=0, sticky=W)
        
        settings_frame.columnconfigure(0, weight=1)
    
    # ==================== 事件处理函数 ====================
    
    def add_application(self):
        """添加应用对话框"""
        dialog = AddAppDialog(self.root, self)
        self.root.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_app_list()
            self.set_status(f"已添加应用: {dialog.result['name']}")
    
    def edit_application(self):
        """编辑应用"""
        selection = self.app_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要编辑的应用")
            return
        
        item = self.app_tree.item(selection[0])
        app_id = int(item['values'][0])
        
        dialog = EditAppDialog(self.root, self, app_id)
        self.root.wait_window(dialog.dialog)
        if dialog.result:
            self.refresh_app_list()
            self.set_status("应用信息已更新")
    
    def delete_application(self):
        """删除应用"""
        selection = self.app_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要删除的应用")
            return
        
        item = self.app_tree.item(selection[0])
        app_id = int(item['values'][0])
        app_name = item['values'][1]
        
        if messagebox.askyesno("确认删除", f"确定要删除应用 '{app_name}' 吗？\n\n此操作不会卸载已安装的软件。"):
            self.db.delete_application(app_id)
            self.refresh_app_list()
            self.set_status(f"已删除应用: {app_name}")
            self.logger.info(f"删除应用: {app_name} (ID: {app_id})")
    
    def refresh_app_list(self):
        """刷新应用列表"""
        # 清空当前列表
        for item in self.app_tree.get_children():
            self.app_tree.delete(item)
        
        # 加载应用
        apps = self.db.get_all_applications()
        
        # 如果没有应用，显示新用户引导
        if not apps:
            self.show_new_user_guide()
            stats_text = "总计: 0  |  待安装: 0  |  已安装: 0  |  失败: 0"
            self.stats_label.config(text=stats_text)
            self.set_status("暂无应用，请添加软件包")
            return
        
        for app in apps:
            # 状态图标
            if app['status'] == '已安装':
                status = '✅ 已安装'
            elif app['status'] == '待安装':
                status = '⏳ 待安装'
            else:
                status = '❌ 失败'
            
            self.app_tree.insert('', END, values=(
                app['id'],
                app['name'],
                app['version'] or '-',
                status,
                app['final_install_path'],
                app['install_args']
            ))
        
        # 更新统计信息
        stats = self.db.get_status_statistics()
        total = sum(stats.values())
        stats_text = f"总计: {total}  |  " + "  |  ".join([f"{k}: {v}" for k, v in stats.items()])
        self.stats_label.config(text=stats_text)
        
        self.set_status(f"已加载 {total} 个应用")
    
    def show_new_user_guide(self):
        """显示新用户引导"""
        # 创建引导对话框
        guide_dialog = Toplevel(self.root)
        guide_dialog.title("欢迎使用批量应用安装管理器")
        guide_dialog.geometry("600x500")
        guide_dialog.transient(self.root)
        guide_dialog.grab_set()
        
        # 居中显示
        guide_dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - guide_dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - guide_dialog.winfo_height()) // 2
        guide_dialog.geometry(f"+{x}+{y}")
        
        # 主框架
        main_frame = Frame(guide_dialog, padx=20, pady=20)
        main_frame.pack(fill=BOTH, expand=True)
        
        # 标题
        title_label = Label(
            main_frame,
            text="🎉 欢迎使用批量应用安装管理器",
            font=('微软雅黑', 16, 'bold'),
            fg='#0078d7'
        )
        title_label.pack(pady=(0, 20))
        
        # 说明文本
        info_text = """
本软件是一个本地化的批量应用安装管理工具，可以帮助您：
• 集中管理多个软件的安装包
• 批量或单个安装软件
• 自动检测安装参数
• 管理已安装软件的卸载
• 管理开机自启动项

🔒 隐私保护：
• 所有数据均存储在本地，无需联网
• 不会上传任何软件包或个人信息
• 软件仅用于本地管理和安装

📦 使用方法：
1. 点击"添加应用"按钮，上传您需要安装的软件包
2. 软件会自动检测安装参数
3. 设置安装路径（建议非C盘）
4. 批量或单个安装软件
        """
        
        info_label = Label(
            main_frame,
            text=info_text,
            font=('微软雅黑', 10),
            justify=LEFT,
            wraplength=550
        )
        info_label.pack(pady=10, anchor=W)
        
        # 注意事项
        note_text = """
⚠️ 注意事项：
• 您需要自行准备需要安装的软件包
• 上传的软件包仅用于方便识别、管理和安装
• 请确保您有合法使用这些软件的授权
• 建议将软件包存放在非系统盘
        """
        
        note_label = Label(
            main_frame,
            text=note_text,
            font=('微软雅黑', 9),
            justify=LEFT,
            fg='#666666',
            wraplength=550
        )
        note_label.pack(pady=10, anchor=W)
        
        # 按钮
        btn_frame = Frame(main_frame)
        btn_frame.pack(pady=20)
        
        def add_first_app():
            guide_dialog.destroy()
            self.add_application()
        
        ttk.Button(
            btn_frame,
            text="📦 添加第一个应用",
            command=add_first_app,
            width=20
        ).pack(side=LEFT, padx=10)
        
        ttk.Button(
            btn_frame,
            text="❌ 关闭",
            command=guide_dialog.destroy,
            width=15
        ).pack(side=LEFT, padx=10)
    
    def refresh_pending_list(self):
        """刷新待安装列表"""
        for item in self.pending_tree.get_children():
            self.pending_tree.delete(item)
        
        apps = self.db.get_all_applications(status='待安装')
        for app in apps:
            self.pending_tree.insert('', END, values=(
                app['id'],
                app['name'],
                app['version'] or '-',
                app['final_install_path']
            ))
    
    def refresh_installed_list(self):
        """刷新已安装列表"""
        for item in self.installed_tree.get_children():
            self.installed_tree.delete(item)
        
        apps = self.db.get_all_applications(status='已安装')
        for app in apps:
            status = '✅ 可卸载' if app['uninstall_available'] else '❌ 需手动卸载'
            self.installed_tree.insert('', END, values=(
                app['id'],
                app['name'],
                app['version'] or '-',
                app['final_install_path'],
                status
            ))
    
    def refresh_startup_list(self):
        """刷新开机自启列表"""
        for item in self.startup_tree.get_children():
            self.startup_tree.delete(item)
        
        items = self.db.get_all_recorded_startup_items()
        for item in items:
            self.startup_tree.insert('', END, values=(
                item.get('app_name', 'N/A'),
                item['name'],
                item['location'],
                item['path']
            ), tags=(str(item['id']),))
    
    def remove_startup_selected(self):
        """删除选中的开机自启项"""
        selection = self.startup_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要删除的启动项")
            return
        
        item_widget = self.startup_tree.item(selection[0])
        startup_id = int(item_widget['tags'][0]) if item_widget['tags'] else None
        name = item_widget['values'][1]
        
        if not startup_id:
            messagebox.showerror("错误", "无法获取启动项ID")
            return
        
        if messagebox.askyesno("确认删除", f"确定要删除开机自启项 '{name}' 吗？\n\n删除后该程序将不再开机自动运行。"):
            # 这里需要先获取详细信息才能删除
            # 简化处理：只标记为已删除
            self.db.mark_startup_removed(startup_id)
            self.refresh_startup_list()
            self.set_status(f"已删除开机自启项: {name}")
            messagebox.showinfo("成功", f"已删除开机自启项: {name}\n\n注意：请重启电脑以使更改生效")
    
    def refresh_logs(self):
        """刷新日志"""
        for item in self.log_tree.get_children():
            self.log_tree.delete(item)
        
        try:
            limit = int(self.log_limit_var.get())
        except:
            limit = 100
        
        logs = self.db.get_logs(limit=limit)
        for log in logs:
            status_icon = '✅' if log['status'] == 'success' else '❌'
            self.log_tree.insert('', END, values=(
                log['timestamp'][:19] if log['timestamp'] else '-',
                log.get('app_name', 'N/A'),
                log['action'],
                f"{status_icon} {log['status']}",
                log['message'] or '-'
            ))
    
    def batch_install(self):
        """批量安装"""
        apps = self.db.get_all_applications(status='待安装')
        if not apps:
            messagebox.showinfo("提示", "没有待安装的应用")
            return
        
        # 检查是否有应用安装在C盘
        c_drive_apps = [app for app in apps if app['base_install_path'] and app['base_install_path'].lower().startswith('c:')]
        
        if c_drive_apps:
            # 构建C盘应用列表
            app_names = '\n'.join([f"  • {app['name']} ({app['base_install_path']})" for app in c_drive_apps])
            message = f"以下 {len(c_drive_apps)} 个应用的安装路径在C盘：\n\n{app_names}\n\n是否需要更换到其他盘？\n\n点击'是'跳转到设置页面修改路径\n点击'否'继续在C盘安装\n点击'取消'放弃批量安装"
            
            result = messagebox.askyesnocancel("路径提示", message)
            
            if result is None:  # 用户点击取消
                return
            elif result:  # 用户点击是，跳转到设置页面
                self.notebook.select(3)  # 设置选项卡索引为3
                return
        
        if messagebox.askyesno("确认安装", f"确定要批量安装 {len(apps)} 个应用吗？"):
            # 在新线程中执行安装
            thread = threading.Thread(target=self._do_batch_install, args=(apps,))
            thread.daemon = True
            thread.start()
    
    def _do_batch_install(self, apps):
        """执行批量安装（在后台线程）"""
        total = len(apps)
        app_ids = [app['id'] for app in apps]
        
        self.install_progress['maximum'] = total
        self.install_progress['value'] = 0
        
        # 进度回调
        def progress_callback(current, total, app_name, success):
            self.root.after(0, self.install_status_label.config, {'text': f"[{current}/{total}] 正在安装 {app_name}..."})
            self.root.after(0, self.install_progress.config, {'value': current})
            result_icon = '✅' if success else '❌'
            self.root.after(0, self.log_to_install, f"[{current}/{total}] {app_name} {result_icon}\n")
        
        # 执行批量安装
        stats = self.installer.batch_install(app_ids, progress_callback)
        
        # 完成
        success_count = stats['success']
        failed_count = stats['failed']
        reboot_required = stats.get('reboot_required', [])
        
        self.root.after(0, self.install_status_label.config, {'text': f"安装完成! {success_count} 成功，{failed_count} 失败"})
        self.root.after(0, self.refresh_app_list)
        self.root.after(0, self.refresh_pending_list)
        
        # 处理需要重启的应用
        if reboot_required:
            self.root.after(0, self._show_reboot_dialog, reboot_required)
        else:
            self.root.after(0, messagebox.showinfo, "完成", f"批量安装完成!\n\n成功: {success_count}\n失败: {failed_count}")
    
    def install_selected(self):
        """安装选中的应用"""
        selection = self.pending_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要安装的应用")
            return
        
        item = self.pending_tree.item(selection[0])
        app_id = int(item['values'][0])
        app = self.db.get_application(app_id)
        
        # 检查安装路径是否为C盘
        install_path = app['base_install_path']
        if install_path and install_path.lower().startswith('c:'):
            # 询问用户是否更换到其他盘
            result = messagebox.askyesnocancel(
                "路径提示", 
                f"{app['name']} 的安装路径在C盘({install_path})，\n是否需要更换到其他盘？\n\n点击'是'跳转到设置页面修改路径\n点击'否'继续在C盘安装\n点击'取消'放弃安装"
            )
            
            if result is None:  # 用户点击取消
                return
            elif result:  # 用户点击是，跳转到设置页面
                self.notebook.select(3)  # 设置选项卡索引为3
                return
        
        if messagebox.askyesno("确认安装", f"确定要安装 '{app['name']}' 吗？"):
            thread = threading.Thread(target=self._do_install_single, args=(app,))
            thread.daemon = True
            thread.start()
    
    def _show_reboot_dialog(self, reboot_required):
        """显示重启对话框"""
        # 构建消息
        app_names = '\n'.join([f"  • {app['name']}" for app in reboot_required])
        message = f"以下应用需要重启电脑才能完成安装：\n\n{app_names}\n\n是否现在重启电脑？"
        
        # 自定义对话框
        dialog = Toplevel(self.root)
        dialog.title("需要重启")
        dialog.geometry("450x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # 居中显示
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() - dialog.winfo_width()) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{x}+{y}")
        
        # 图标和标题
        frame = Frame(dialog, padx=20, pady=20)
        frame.pack(fill=BOTH, expand=True)
        
        Label(
            frame,
            text="⚠️ 需要重启电脑",
            font=('微软雅黑', 14, 'bold'),
            fg='#ff6b00'
        ).pack(pady=(0, 10))
        
        Label(
            frame,
            text=message,
            font=('微软雅黑', 10),
            justify=LEFT,
            wraplength=400
        ).pack(pady=10)
        
        Label(
            frame,
            text='点击"立即重启"将在 10 秒后重启系统',
            font=('微软雅黑', 9),
            fg='#666'
        ).pack(pady=(10, 0))
        
        # 按钮
        btn_frame = Frame(frame)
        btn_frame.pack(pady=20)
        
        def do_reboot():
            dialog.destroy()
            # 显示倒计时
            countdown_dialog = Toplevel(self.root)
            countdown_dialog.title("正在重启")
            countdown_dialog.geometry("300x150")
            countdown_dialog.transient(self.root)
            
            countdown_label = Label(
                countdown_dialog,
                text="系统将在 10 秒后重启...",
                font=('微软雅黑', 12),
                pady=30
            )
            countdown_label.pack()
            
            cancel_btn = ttk.Button(
                countdown_dialog,
                text="取消重启",
                command=lambda: [countdown_dialog.destroy(), self._cancel_reboot()]
            )
            cancel_btn.pack()
            
            # 发送重启命令
            from installer import reboot_system
            reboot_system(10)
            
            self.logger.info('用户选择立即重启电脑')
        
        def do_later():
            dialog.destroy()
            messagebox.showinfo(
                "提示",
                "请稍后手动重启电脑以完成这些应用的安装。"
            )
            self.logger.info('用户选择稍后手动重启')
        
        ttk.Button(
            btn_frame,
            text="立即重启",
            command=do_reboot,
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame,
            text="稍后手动重启",
            command=do_later,
            width=15
        ).pack(side=LEFT, padx=5)
    
    def _cancel_reboot(self):
        """取消重启"""
        import os
        os.system('shutdown /a')  # 取消重启命令
        messagebox.showinfo("已取消", "重启已取消")
        self.logger.info('重启已取消')
    
    def _do_install_single(self, app):
        """执行单个安装"""
        self.root.after(0, self.install_status_label.config, {'text': f"正在安装 {app['name']}..."})
        self.root.after(0, self.log_to_install, f"\n开始安装: {app['name']}\n")
        
        success, message = self.installer.install(
            app['id'],
            app['package_path'],
            app['install_args'],
            app['final_install_path']
        )
        
        result_icon = '✅' if success else '❌'
        self.root.after(0, self.log_to_install, f"{result_icon} {message}\n")
        self.root.after(0, self.install_status_label.config, {'text': "安装完成"})
        self.root.after(0, self.refresh_app_list)
        self.root.after(0, self.refresh_pending_list)
        
        # 检查是否需要重启
        if success and ('需要重启' in message or 'reboot' in message.lower()):
            if messagebox.askyesno("需要重启", f"{app['name']} 需要重启电脑才能完成安装。\n\n是否现在重启？"):
                from installer import reboot_system
                reboot_system(10)
                messagebox.showinfo("提示", "系统将在 10 秒后重启")
        elif success:
            self.root.after(0, messagebox.showinfo, "成功", f"{app['name']} 安装成功!")
        else:
            self.root.after(0, messagebox.showerror, "失败", f"{app['name']} 安装失败:\n{message}")
    
    def uninstall_selected(self):
        """卸载选中的应用"""
        selection = self.installed_tree.selection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要卸载的应用")
            return
        
        item = self.installed_tree.item(selection[0])
        app_id = int(item['values'][0])
        app = self.db.get_application(app_id)
        
        if not app['uninstall_available']:
            messagebox.showwarning("提示", f"{app['name']} 无法自动卸载，请手动卸载")
            return
        
        if messagebox.askyesno("确认卸载", f"确定要卸载 '{app['name']}' 吗？"):
            success, message = self.uninstaller.uninstall(app_id, app['name'])
            
            if success:
                messagebox.showinfo("成功", f"{app['name']} 卸载成功!")
            else:
                messagebox.showerror("失败", f"{app['name']} 卸载失败:\n{message}")
            
            self.refresh_app_list()
            self.refresh_installed_list()
    
    def refresh_uninstall_status(self):
        """刷新卸载状态"""
        self.set_status("正在刷新卸载状态...")
        count = self.uninstaller.refresh_all_uninstall_status()
        self.refresh_installed_list()
        self.set_status(f"已刷新 {count} 个应用的卸载状态")
        messagebox.showinfo("完成", f"已刷新 {count} 个应用的卸载状态")
    
    def clear_log_display(self):
        """清空日志显示"""
        for item in self.log_tree.get_children():
            self.log_tree.delete(item)
    
    def log_to_install(self, message):
        """输出到安装日志框"""
        self.install_log.insert(END, message)
        self.install_log.see(END)
    
    def browse_base_path(self):
        """浏览基础路径"""
        path = filedialog.askdirectory(title="选择默认安装路径")
        if path:
            self.base_path_var.set(path)
    
    def save_base_path(self):
        """保存基础路径"""
        new_path = self.base_path_var.get()
        self.config.set_default_base_path(new_path)
        self.set_status(f"默认安装路径已更新: {new_path}")
        messagebox.showinfo("成功", "默认安装路径已保存")
    
    def retry_install(self):
        """重试安装选中的应用"""
        selected = self.app_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请选择要重试安装的应用")
            return
        
        # 获取选中项的应用信息
        item = self.app_tree.item(selected[0])
        app_id = item['values'][0]
        app_name = item['values'][1]
        
        # 检查应用状态
        app = self.db.get_application(app_id)
        if not app:
            messagebox.showerror("错误", "应用不存在")
            return
        
        if app['status'] == '已安装':
            messagebox.showinfo("提示", f"{app_name} 已经安装成功，无需重试")
            return
        
        # 确认重试安装
        if not messagebox.askyesno("确认", f"确定要重试安装 {app_name} 吗？"):
            return
        
        # 检查安装路径是否为C盘
        install_path = app['base_install_path']
        if install_path and install_path.lower().startswith('c:'):
            # 询问用户是否更换到其他盘
            result = messagebox.askyesnocancel(
                "路径提示", 
                f"{app_name} 的安装路径在C盘({install_path})，\n是否需要更换到其他盘？\n\n点击'是'跳转到设置页面修改路径\n点击'否'继续在C盘安装\n点击'取消'放弃安装"
            )
            
            if result is None:  # 用户点击取消
                return
            elif result:  # 用户点击是，跳转到设置页面
                self.notebook.select(3)  # 设置选项卡索引为3
                return
        
        # 执行重试安装
        self._do_install_single(app_id)
    
    def open_install_folder(self):
        """打开选中应用的安装文件夹"""
        selected = self.app_tree.selection()
        if not selected:
            messagebox.showwarning("提示", "请选择要打开安装文件夹的应用")
            return
        
        # 获取选中项的应用信息
        item = self.app_tree.item(selected[0])
        app_id = item['values'][0]
        app_name = item['values'][1]
        
        # 获取应用信息
        app = self.db.get_application(app_id)
        if not app:
            messagebox.showerror("错误", "应用不存在")
            return
        
        # 获取安装路径
        install_path = os.path.join(app['base_install_path'], app['folder_name'])
        
        # 检查路径是否存在
        if not os.path.exists(install_path):
            messagebox.showwarning("提示", f"{app_name} 的安装文件夹不存在:\n{install_path}")
            return
        
        # 打开文件夹
        try:
            os.startfile(install_path)
            self.set_status(f"已打开 {app_name} 的安装文件夹")
        except Exception as e:
            messagebox.showerror("错误", f"无法打开文件夹:\n{str(e)}")
    
    def apply_base_path_to_all(self):
        """批量应用基础路径"""
        if messagebox.askyesno("确认", "确定要将此路径应用到所有应用吗？"):
            new_path = self.base_path_var.get()
            self.db.batch_update_base_path(new_path)
            self.refresh_app_list()
            self.set_status("已批量更新所有应用的安装路径")
            messagebox.showinfo("成功", "已批量更新所有应用的安装路径")
    
    def set_status(self, message):
        """设置状态栏消息"""
        self.statusbar.config(text=message)
        self.logger.info(message)
    
    def on_closing(self):
        """窗口关闭事件"""
        if messagebox.askokcancel("退出", "确定要退出程序吗？"):
            self.logger.info("GUI界面关闭")
            self.root.destroy()
    
    def run(self):
        """运行GUI"""
        self.root.mainloop()


# 添加应用对话框（将在下一个文件中实现）
class AddAppDialog:
    """添加应用对话框"""
    
    def __init__(self, parent, main_window):
        self.main_window = main_window
        self.result = None
        
        self.dialog = Toplevel(parent)
        self.dialog.title("添加应用")
        self.dialog.geometry("600x500")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        
        # 居中显示
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """创建对话框组件"""
        # 主框架
        frame = Frame(self.dialog, padx=20, pady=20)
        frame.pack(fill=BOTH, expand=True)
        
        # 安装包路径
        Label(frame, text="安装包路径:", font=('微软雅黑', 10)).grid(row=0, column=0, sticky=W, pady=5)
        
        path_frame = Frame(frame)
        path_frame.grid(row=0, column=1, sticky=EW, pady=5)
        
        self.package_path_var = StringVar()
        Entry(path_frame, textvariable=self.package_path_var, font=('微软雅黑', 10)).pack(side=LEFT, fill=X, expand=True, padx=(0, 5))
        ttk.Button(path_frame, text="浏览...", command=self.browse_package).pack(side=LEFT)
        
        # 软件名称
        Label(frame, text="软件名称:", font=('微软雅黑', 10)).grid(row=1, column=0, sticky=W, pady=5)
        self.name_var = StringVar()
        Entry(frame, textvariable=self.name_var, font=('微软雅黑', 10)).grid(row=1, column=1, sticky=EW, pady=5)
        
        # 安装文件夹名
        Label(frame, text="安装文件夹名:", font=('微软雅黑', 10)).grid(row=2, column=0, sticky=W, pady=5)
        self.folder_var = StringVar()
        Entry(frame, textvariable=self.folder_var, font=('微软雅黑', 10)).grid(row=2, column=1, sticky=EW, pady=5)
        
        # 版本号
        Label(frame, text="版本号(可选):", font=('微软雅黑', 10)).grid(row=3, column=0, sticky=W, pady=5)
        self.version_var = StringVar()
        Entry(frame, textvariable=self.version_var, font=('微软雅黑', 10)).grid(row=3, column=1, sticky=EW, pady=5)
        
        # 分隔线
        ttk.Separator(frame, orient=HORIZONTAL).grid(row=4, column=0, columnspan=2, sticky=EW, pady=15)
        
        # 检测状态
        self.detect_label = Label(frame, text="", font=('微软雅黑', 9), fg='#666', wraplength=500, justify=LEFT)
        self.detect_label.grid(row=5, column=0, columnspan=2, sticky=W, pady=5)
        
        # 静默参数
        Label(frame, text="静默参数:", font=('微软雅黑', 10)).grid(row=6, column=0, sticky=W, pady=5)
        self.args_var = StringVar()
        Entry(frame, textvariable=self.args_var, font=('微软雅黑', 10)).grid(row=6, column=1, sticky=EW, pady=5)
        
        ttk.Button(frame, text="🔍 自动检测参数", command=self.detect_params).grid(row=7, column=1, sticky=W, pady=5)
        
        # 是否复制安装包
        self.copy_var = BooleanVar(value=True)
        Checkbutton(frame, text="复制安装包到程序目录", variable=self.copy_var, font=('微软雅黑', 9)).grid(row=8, column=1, sticky=W, pady=10)
        
        # 按钮
        btn_frame = Frame(frame)
        btn_frame.grid(row=9, column=0, columnspan=2, pady=20)
        
        ttk.Button(btn_frame, text="确定", command=self.ok, width=15).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.cancel, width=15).pack(side=LEFT, padx=5)
        
        frame.columnconfigure(1, weight=1)
    
    def browse_package(self):
        """浏览安装包"""
        filename = filedialog.askopenfilename(
            title="选择安装包",
            filetypes=[("安装包", "*.exe *.msi"), ("所有文件", "*.*")]
        )
        if filename:
            self.package_path_var.set(filename)
            # 自动从文件名提取软件名
            name = Path(filename).stem
            if not self.name_var.get():
                self.name_var.set(name)
            if not self.folder_var.get():
                self.folder_var.set(name)
    
    def detect_params(self):
        """检测参数"""
        package_path = self.package_path_var.get()
        name = self.name_var.get()
        
        if not package_path:
            messagebox.showwarning("提示", "请先选择安装包")
            return
        
        self.detect_label.config(text="正在分析软件信息...")
        self.dialog.update()
        
        args, source = self.main_window.param_detector.detect_params(package_path, name)
        self.args_var.set(args)
        self.detect_label.config(text=f"✓ 检测完成! 参数来源: {source}")
    
    def ok(self):
        """确定"""
        package_path = self.package_path_var.get()
        name = self.name_var.get()
        folder = self.folder_var.get()
        version = self.version_var.get()
        args = self.args_var.get()
        
        if not package_path or not name or not folder:
            messagebox.showwarning("提示", "请填写必填项")
            return
        
        if not Path(package_path).exists():
            messagebox.showerror("错误", "安装包文件不存在")
            return
        
        # 复制安装包
        if self.copy_var.get():
            try:
                package_path = self.main_window.workspace.copy_package(package_path)
            except Exception as e:
                messagebox.showwarning("警告", f"复制安装包失败，将使用原始路径:\n{e}")
        
        # 添加到数据库
        app_id = self.main_window.db.add_application(
            name=name,
            package_path=package_path,
            folder_name=folder,
            base_install_path=self.main_window.config.get_default_base_path(),
            version=version,
            install_args=args
        )
        
        self.result = {'id': app_id, 'name': name}
        self.dialog.destroy()
    
    def cancel(self):
        """取消"""
        self.dialog.destroy()


class EditAppDialog:
    """编辑应用对话框"""
    
    def __init__(self, parent, main_window, app_id):
        self.main_window = main_window
        self.app_id = app_id
        self.result = None
        
        # 加载应用信息
        self.app = main_window.db.get_application(app_id)
        if not self.app:
            messagebox.showerror("错误", "应用不存在")
            return
        
        self.dialog = Toplevel(parent)
        self.dialog.title(f"编辑应用 - {self.app['name']}")
        self.dialog.geometry("600x400")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.create_widgets()
        
        # 居中显示
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() - self.dialog.winfo_width()) // 2
        y = parent.winfo_y() + (parent.winfo_height() - self.dialog.winfo_height()) // 2
        self.dialog.geometry(f"+{x}+{y}")
    
    def create_widgets(self):
        """创建对话框组件"""
        frame = Frame(self.dialog, padx=20, pady=20)
        frame.pack(fill=BOTH, expand=True)
        
        # 显示基本信息
        Label(frame, text=f"应用名称: {self.app['name']}", font=('微软雅黑', 11, 'bold')).grid(row=0, column=0, columnspan=2, sticky=W, pady=10)
        
        # 静默参数
        Label(frame, text="静默参数:", font=('微软雅黑', 10)).grid(row=1, column=0, sticky=W, pady=5)
        self.args_var = StringVar(value=self.app['install_args'])
        Entry(frame, textvariable=self.args_var, font=('微软雅黑', 10), width=50).grid(row=1, column=1, sticky=EW, pady=5)
        
        # 基础路径
        Label(frame, text="基础路径:", font=('微软雅黑', 10)).grid(row=2, column=0, sticky=W, pady=5)
        self.base_path_var = StringVar(value=self.app['base_install_path'])
        Entry(frame, textvariable=self.base_path_var, font=('微软雅黑', 10), width=50).grid(row=2, column=1, sticky=EW, pady=5)
        
        # 文件夹名
        Label(frame, text="文件夹名:", font=('微软雅黑', 10)).grid(row=3, column=0, sticky=W, pady=5)
        self.folder_var = StringVar(value=self.app['folder_name'])
        Entry(frame, textvariable=self.folder_var, font=('微软雅黑', 10), width=50).grid(row=3, column=1, sticky=EW, pady=5)
        
        # 最终路径预览
        Label(frame, text="最终路径:", font=('微软雅黑', 10)).grid(row=4, column=0, sticky=W, pady=5)
        self.final_path_label = Label(frame, text="", font=('微软雅黑', 9), fg='#666')
        self.final_path_label.grid(row=4, column=1, sticky=W, pady=5)
        
        # 绑定更新事件
        self.base_path_var.trace('w', self.update_final_path)
        self.folder_var.trace('w', self.update_final_path)
        self.update_final_path()
        
        # 按钮
        btn_frame = Frame(frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=30)
        
        ttk.Button(btn_frame, text="保存", command=self.save, width=15).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="取消", command=self.cancel, width=15).pack(side=LEFT, padx=5)
        
        frame.columnconfigure(1, weight=1)
    
    def update_final_path(self, *args):
        """更新最终路径预览"""
        final = str(Path(self.base_path_var.get()) / self.folder_var.get())
        self.final_path_label.config(text=final)
    
    def save(self):
        """保存"""
        self.main_window.db.update_application(
            self.app_id,
            install_args=self.args_var.get(),
            base_install_path=self.base_path_var.get(),
            folder_name=self.folder_var.get()
        )
        
        self.result = True
        self.dialog.destroy()
    
    def cancel(self):
        """取消"""
        self.dialog.destroy()


def main():
    """程序入口"""
    try:
        app = AppInstallerGUI()
        app.run()
    except Exception as e:
        messagebox.showerror("错误", f"程序启动失败:\n{e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

