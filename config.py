# -*- coding: utf-8 -*-
"""
配置管理模块
管理默认安装路径等配置信息
"""

import json
from pathlib import Path
import ctypes
import sys


class Config:
    """配置管理器"""
    
    DEFAULT_CONFIG = {
        'default_base_path': 'C:\\Program Files',
        'default_timeout': 600,  # 默认安装超时时间（秒）
        'network_query_timeout': 3,  # 网络查询超时时间（秒）
    }
    
    def __init__(self, config_file: str = None):
        """
        初始化配置管理器
        
        Args:
            config_file: 配置文件路径（可选）
        """
        self.config_file = Path(config_file) if config_file else None
        self.config = self.DEFAULT_CONFIG.copy()
        
        # 如果配置文件存在，加载配置
        if self.config_file and self.config_file.exists():
            self.load_config()
    
    def load_config(self):
        """从文件加载配置"""
        try:
            if self.config_file and self.config_file.exists():
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    self.config.update(loaded_config)
        except Exception:
            # 加载失败，使用默认配置
            pass
    
    def save_config(self):
        """保存配置到文件"""
        try:
            if self.config_file:
                self.config_file.parent.mkdir(parents=True, exist_ok=True)
                with open(self.config_file, 'w', encoding='utf-8') as f:
                    json.dump(self.config, f, ensure_ascii=False, indent=4)
        except Exception:
            pass
    
    def get(self, key: str, default=None):
        """
        获取配置项
        
        Args:
            key: 配置键
            default: 默认值
        
        Returns:
            配置值
        """
        return self.config.get(key, default)
    
    def set(self, key: str, value):
        """
        设置配置项
        
        Args:
            key: 配置键
            value: 配置值
        """
        self.config[key] = value
        self.save_config()
    
    def get_default_base_path(self) -> str:
        """获取默认基础安装路径"""
        return self.config.get('default_base_path', 'C:\\Program Files')
    
    def set_default_base_path(self, path: str):
        """
        设置默认基础安装路径
        
        Args:
            path: 新的默认路径
        """
        self.set('default_base_path', path)
    
    @staticmethod
    def is_admin() -> bool:
        """
        检查是否以管理员权限运行
        
        Returns:
            是否是管理员
        """
        try:
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False
    
    @staticmethod
    def check_write_permission(directory: Path) -> bool:
        """
        检查目录写权限
        
        Args:
            directory: 要检查的目录
        
        Returns:
            是否有写权限
        """
        try:
            directory.mkdir(parents=True, exist_ok=True)
            test_file = directory / '.write_test'
            test_file.touch()
            test_file.unlink()
            return True
        except Exception:
            return False
    
    @staticmethod
    def request_admin_privileges():
        """
        请求管理员权限（重启程序）
        """
        try:
            if sys.platform == 'win32':
                # 以管理员权限重新运行程序
                ctypes.windll.shell32.ShellExecuteW(
                    None, 
                    "runas", 
                    sys.executable, 
                    " ".join(sys.argv), 
                    None, 
                    1
                )
                sys.exit(0)
        except Exception:
            pass


class WorkspaceManager:
    """工作目录管理器"""
    
    def __init__(self, base_dir: Path):
        """
        初始化工作目录管理器
        
        Args:
            base_dir: 程序根目录
        """
        self.base_dir = base_dir
        self.data_dir = base_dir / 'data'
        self.packages_dir = self.data_dir / 'packages'
        self.logs_dir = self.data_dir / 'logs'
        self.db_path = self.data_dir / 'app_manager.db'
    
    def initialize(self) -> bool:
        """
        初始化工作目录
        
        Returns:
            是否成功初始化
        """
        try:
            # 创建目录结构
            self.data_dir.mkdir(exist_ok=True)
            self.packages_dir.mkdir(exist_ok=True)
            self.logs_dir.mkdir(exist_ok=True)
            
            # 测试写权限
            if not Config.check_write_permission(self.data_dir):
                return False
            
            return True
        
        except Exception:
            return False
    
    def get_package_copy_path(self, original_filename: str) -> Path:
        """
        获取安装包复制后的路径
        
        Args:
            original_filename: 原始文件名
        
        Returns:
            复制目标路径
        """
        return self.packages_dir / original_filename
    
    def copy_package(self, source_path: str) -> str:
        """
        复制安装包到packages目录
        
        Args:
            source_path: 源文件路径
        
        Returns:
            复制后的相对路径（相对于程序根目录）
        """
        import shutil
        
        source = Path(source_path)
        target = self.get_package_copy_path(source.name)
        
        # 如果目标已存在且相同，不重复复制
        if target.exists() and target.stat().st_size == source.stat().st_size:
            return self.to_relative_path(target)
        
        shutil.copy2(source, target)
        return self.to_relative_path(target)
    
    def to_relative_path(self, abs_path: Path) -> str:
        """
        将绝对路径转换为相对于程序根目录的相对路径
        
        Args:
            abs_path: 绝对路径
        
        Returns:
            相对路径字符串
        """
        try:
            # 尝试计算相对路径
            rel_path = abs_path.relative_to(self.base_dir)
            return str(rel_path)
        except ValueError:
            # 如果不在程序目录下，返回绝对路径
            return str(abs_path)
    
    def to_absolute_path(self, rel_path: str) -> str:
        """
        将相对路径转换为绝对路径
        
        Args:
            rel_path: 相对路径（相对于程序根目录）
        
        Returns:
            绝对路径字符串
        """
        path = Path(rel_path)
        
        # 如果已经是绝对路径，直接返回
        if path.is_absolute():
            return str(path)
        
        # 否则，基于程序根目录计算绝对路径
        return str(self.base_dir / path)


if __name__ == '__main__':
    # 测试代码
    print('配置管理测试：')
    
    # 测试配置
    config = Config('./test_data/config.json')
    print(f'默认安装路径: {config.get_default_base_path()}')
    
    config.set_default_base_path('D:\\Program Files')
    print(f'新的默认路径: {config.get_default_base_path()}')
    
    # 测试权限
    print(f'是否管理员: {Config.is_admin()}')
    
    # 测试工作目录
    workspace = WorkspaceManager(Path('./test_workspace'))
    success = workspace.initialize()
    print(f'工作目录初始化: {"成功" if success else "失败"}')
    
    print('配置管理模块测试完成')

