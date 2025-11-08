# -*- coding: utf-8 -*-
"""
静默参数检测模块
自动检测Windows安装包的静默安装参数
"""

import re
import subprocess
from pathlib import Path
from typing import Optional, Tuple
import requests


class ParamDetector:
    """静默参数检测器"""
    
    # 常见软件的静默参数库
    KNOWN_SOFTWARE = {
        'chrome': '/silent /install',
        'firefox': '/S',
        '7-zip': '/S',
        '7zip': '/S',
        'winrar': '/S',
        'notepad++': '/S',
        'vscode': '/VERYSILENT /MERGETASKS=!runcode',
        'git': '/VERYSILENT',
        'python': '/quiet InstallAllUsers=1 PrependPath=1',
        'jre': '/s',
        'jdk': '/s',
        'vlc': '/S',
        'steam': '/S',
        'discord': '/S',
        'zoom': '/silent',
        'teamviewer': '/S',
        'anydesk': '/S',
        'putty': '/VERYSILENT',
    }
    
    # 打包工具特征和对应参数
    INSTALLER_SIGNATURES = {
        'NSIS': {
            'signature': [b'Nullsoft', b'NSIS'],
            'params': '/S',
            'dir_param': '/D='
        },
        'Inno Setup': {
            'signature': [b'Inno Setup'],
            'params': '/VERYSILENT /NORESTART',
            'dir_param': '/DIR='
        },
        'InstallShield': {
            'signature': [b'InstallShield'],
            'params': '/s /v/qn',
            'dir_param': 'INSTALLDIR='
        }
    }
    
    def __init__(self, database=None):
        """
        初始化参数检测器
        
        Args:
            database: Database实例，用于缓存查询
        """
        self.db = database
    
    def detect_params(self, package_path: str, software_name: str = '') -> Tuple[str, str]:
        """
        检测静默安装参数（主入口）
        
        Args:
            package_path: 安装包文件路径
            software_name: 软件名称（可选，用于缓存查询和网络搜索）
        
        Returns:
            (install_args, source) 元组
            install_args: 检测到的参数
            source: 参数来源（缓存/网络/本地库/识别/默认）
        """
        package_path = Path(package_path)
        
        if not package_path.exists():
            return '', 'error'
        
        # 1. 查询缓存
        if self.db and software_name:
            cached = self.db.get_cached_params(software_name)
            if cached:
                return cached, '缓存'
        
        # 2. 网络查询（静默处理，不阻塞）
        if software_name:
            network_result = self._query_network(software_name)
            if network_result:
                # 缓存结果
                if self.db:
                    self.db.cache_params(software_name, network_result, '网络')
                return network_result, '网络'
        
        # 3. 本地参数库匹配
        local_result = self._match_local_database(package_path.name, software_name)
        if local_result:
            if self.db and software_name:
                self.db.cache_params(software_name, local_result, '本地库')
            return local_result, '本地库'
        
        # 4. 文件类型判断
        if package_path.suffix.lower() == '.msi':
            params = '/qn /norestart'
            return params, 'MSI标准'
        
        # 5. 打包工具识别（仅.exe）
        if package_path.suffix.lower() == '.exe':
            detected = self._detect_installer_type(package_path)
            if detected:
                if self.db and software_name:
                    self.db.cache_params(software_name, detected, '工具识别')
                return detected, '工具识别'
        
        # 6. 默认参数
        default_params = '/S'
        return default_params, '默认'
    
    def _query_network(self, software_name: str, timeout: int = 3) -> Optional[str]:
        """
        从网络查询静默参数（静默处理，超时自动失败）
        
        Args:
            software_name: 软件名称
            timeout: 超时时间（秒）
        
        Returns:
            检测到的参数，失败返回None
        """
        try:
            # 方案1: 尝试查询 silentinstallhq.com 的模拟
            # 注意：实际使用时需要根据真实API调整
            # 这里仅作示例，实际可能需要爬虫或API
            
            # 简化处理：直接返回None，避免网络依赖
            # 实际部署时可以实现真实的网络查询
            return None
            
            # 示例代码（需要实际API）：
            # url = f"https://api.example.com/silent-params?name={software_name}"
            # response = requests.get(url, timeout=timeout)
            # if response.status_code == 200:
            #     data = response.json()
            #     return data.get('params')
            
        except Exception:
            # 网络查询失败，静默处理
            return None
    
    def _match_local_database(self, filename: str, software_name: str) -> Optional[str]:
        """
        匹配本地参数库
        
        Args:
            filename: 文件名
            software_name: 软件名称
        
        Returns:
            匹配到的参数，未匹配返回None
        """
        # 将文件名和软件名转为小写进行匹配
        search_text = f"{filename} {software_name}".lower()
        
        for keyword, params in self.KNOWN_SOFTWARE.items():
            if keyword in search_text:
                return params
        
        return None
    
    def _detect_installer_type(self, exe_path: Path) -> Optional[str]:
        """
        检测.exe安装包的打包工具类型
        
        Args:
            exe_path: .exe文件路径
        
        Returns:
            检测到的参数，未检测到返回None
        """
        try:
            # 读取文件的前1MB内容进行特征匹配
            with open(exe_path, 'rb') as f:
                content = f.read(1024 * 1024)
            
            # 检测各种打包工具的特征
            for tool_name, tool_info in self.INSTALLER_SIGNATURES.items():
                for signature in tool_info['signature']:
                    if signature in content:
                        return tool_info['params']
            
            return None
            
        except Exception:
            return None
    
    def get_dir_param_format(self, package_path: str) -> str:
        """
        获取安装目录参数的格式
        
        Args:
            package_path: 安装包路径
        
        Returns:
            目录参数格式（如 /D=, /DIR=, INSTALLDIR= 等）
        """
        package_path = Path(package_path)
        
        # MSI使用特定格式
        if package_path.suffix.lower() == '.msi':
            return 'INSTALLDIR='
        
        # 检测打包工具
        if package_path.suffix.lower() == '.exe':
            try:
                with open(package_path, 'rb') as f:
                    content = f.read(1024 * 1024)
                
                for tool_name, tool_info in self.INSTALLER_SIGNATURES.items():
                    for signature in tool_info['signature']:
                        if signature in content:
                            return tool_info.get('dir_param', '/D=')
            except Exception:
                pass
        
        # 默认使用NSIS格式
        return '/D='
    
    def build_install_command(self, package_path: str, install_args: str, 
                            target_dir: str = '') -> str:
        """
        构建完整的安装命令
        
        Args:
            package_path: 安装包路径
            install_args: 静默参数
            target_dir: 目标安装目录（可选）
        
        Returns:
            完整的安装命令
        """
        package_path = Path(package_path)
        
        if package_path.suffix.lower() == '.msi':
            # MSI安装命令
            cmd = f'msiexec /i "{package_path}" {install_args}'
            if target_dir:
                cmd += f' INSTALLDIR="{target_dir}"'
        else:
            # EXE安装命令
            cmd = f'"{package_path}" {install_args}'
            if target_dir:
                dir_param = self.get_dir_param_format(package_path)
                # 某些参数格式不需要引号，某些需要
                if dir_param in ['/D=']:
                    # NSIS格式：/D= 必须是最后一个参数且不带引号
                    cmd += f' {dir_param}{target_dir}'
                elif dir_param in ['/DIR=']:
                    # Inno Setup格式：带引号
                    cmd += f' {dir_param}"{target_dir}"'
                else:
                    # InstallShield等：直接拼接
                    cmd += f' {dir_param}"{target_dir}"'
        
        return cmd

