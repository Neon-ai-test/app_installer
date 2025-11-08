# -*- coding: utf-8 -*-
"""
安装器模块
执行静默安装操作
"""

import subprocess
import time
from pathlib import Path
from typing import Tuple, Optional


class Installer:
    """应用安装器"""
    
    def __init__(self, logger=None, database=None, workspace=None, startup_manager=None):
        """
        初始化安装器
        
        Args:
            logger: 日志记录器实例
            database: 数据库实例
            workspace: WorkspaceManager实例（用于路径转换）
            startup_manager: StartupManager实例（用于检测开机自启）
        """
        self.logger = logger
        self.db = database
        self.workspace = workspace
        self.startup_manager = startup_manager
    
    def install(self, app_id: int, package_path: str, install_args: str, 
                target_dir: str, timeout: int = 600, allow_fallback: bool = True) -> Tuple[bool, str]:
        """
        执行安装（智能回退：静默失败则自动尝试正常安装）
        
        Args:
            app_id: 应用ID（用于日志记录）
            package_path: 安装包路径（可能是相对路径）
            install_args: 静默安装参数
            target_dir: 目标安装目录
            timeout: 超时时间（秒），默认10分钟
            allow_fallback: 是否允许回退到正常安装（默认True）
        
        Returns:
            (success, message) 元组
            success: 是否成功
            message: 结果消息
        """
        # 如果有workspace，将相对路径转换为绝对路径
        if self.workspace:
            package_path = self.workspace.to_absolute_path(package_path)
        
        package_path = Path(package_path)
        
        # 验证安装包存在
        if not package_path.exists():
            msg = f'安装包不存在: {package_path}'
            if self.logger:
                self.logger.error(msg)
            if self.db:
                self.db.add_log(app_id, 'install', 'failed', msg)
            return False, msg
        
        # 创建目标目录
        try:
            target_dir_path = Path(target_dir)
            target_dir_path.mkdir(parents=True, exist_ok=True)
            if self.logger:
                self.logger.info(f'创建安装目录: {target_dir}')
        except Exception as e:
            msg = f'无法创建安装目录: {e}'
            if self.logger:
                self.logger.error(msg)
            if self.db:
                self.db.add_log(app_id, 'install', 'failed', msg)
            return False, msg
        
        # 构建安装命令
        cmd = self._build_install_command(package_path, install_args, target_dir)
        
        if self.logger:
            self.logger.info(f'执行安装命令: {cmd}')
        
        # 安装前记录开机自启项
        before_startup = []
        if self.startup_manager:
            before_startup = self.startup_manager.get_all_startup_items()
        
        # 第一次尝试：静默安装
        success, message, return_code = self._execute_install(cmd, timeout, is_silent=True)
        
        # 如果静默安装失败且允许回退，尝试正常安装
        if not success and allow_fallback and return_code not in [0, 3010]:
            if self.logger:
                self.logger.info('静默安装失败，尝试正常安装模式...')
            
            # 构建正常安装命令（移除静默参数）
            fallback_cmd = self._build_normal_install_command(package_path, target_dir)
            
            if self.logger:
                self.logger.info(f'执行正常安装: {fallback_cmd}')
            
            # 第二次尝试：正常安装（带界面）
            success, message, return_code = self._execute_install(fallback_cmd, timeout, is_silent=False)
            
            if success:
                message = '安装成功（使用正常安装模式）'
                if self.logger:
                    self.logger.info('正常安装模式成功')
        
        # 安装成功后检测新增的开机自启项
        if success and self.startup_manager and self.db:
            # 获取应用名称
            app = self.db.get_application(app_id)
            if app:
                new_startup_items = self.startup_manager.track_installation_startup(
                    app_id, app['name'], before_startup
                )
                
                # 记录到数据库
                if new_startup_items:
                    self.db.record_startup_items(app_id, new_startup_items)
        
        # 记录最终结果
        if success:
            if self.db:
                self.db.add_log(app_id, 'install', 'success', message)
                self.db.update_install_status(app_id, '已安装')
        else:
            if self.db:
                self.db.add_log(app_id, 'install', 'failed', message)
                self.db.update_install_status(app_id, '失败')
        
        return success, message
    
    def _execute_install(self, cmd: str, timeout: int, is_silent: bool) -> Tuple[bool, str, int]:
        """
        执行安装命令
        
        Args:
            cmd: 安装命令
            timeout: 超时时间
            is_silent: 是否静默安装
        
        Returns:
            (success, message, return_code) 元组
        """
        try:
            # 使用subprocess执行安装命令
            creation_flags = 0
            if is_silent and hasattr(subprocess, 'CREATE_NO_WINDOW'):
                creation_flags = subprocess.CREATE_NO_WINDOW
            
            process = subprocess.Popen(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=creation_flags
            )
            
            # 等待安装完成
            try:
                stdout, stderr = process.communicate(timeout=timeout)
                return_code = process.returncode
            except subprocess.TimeoutExpired:
                process.kill()
                msg = f'安装超时（超过{timeout}秒）'
                if self.logger:
                    self.logger.error(msg)
                return False, msg, -1
            
            # 检查返回码
            if return_code == 0:
                msg = '安装成功'
                if self.logger:
                    self.logger.info(msg)
                return True, msg, return_code
            elif return_code == 3010:
                msg = '安装成功（需要重启）'
                if self.logger:
                    self.logger.warning(msg)
                return True, msg, return_code
            else:
                stderr_msg = stderr.decode('gbk', errors='ignore').strip() if stderr else ''
                msg = f'安装失败（返回码: {return_code}）'
                if stderr_msg:
                    msg += f' - {stderr_msg}'
                if self.logger:
                    self.logger.error(msg)
                return False, msg, return_code
        
        except Exception as e:
            msg = f'安装过程出错: {str(e)}'
            if self.logger:
                self.logger.error(msg)
            return False, msg, -1
    
    def _build_normal_install_command(self, package_path: Path, target_dir: str = '') -> str:
        """
        构建正常安装命令（不带静默参数）
        
        Args:
            package_path: 安装包路径
            target_dir: 目标目录
        
        Returns:
            正常安装命令
        """
        if package_path.suffix.lower() == '.msi':
            # MSI：使用最小界面模式
            cmd = f'msiexec /i "{package_path}" /qb /norestart'  # /qb = 基本界面, /norestart = 不重启
            if target_dir:
                cmd += f' INSTALLDIR="{target_dir}"'
        else:
            # EXE：直接运行，不带静默参数
            # 尝试添加常见的"不重启"参数
            cmd = f'"{package_path}" /norestart'
            # 某些安装程序支持目标目录参数
            if target_dir:
                # 尝试常见的目录参数格式
                cmd += f' /D={target_dir}'
        
        return cmd
    
    def _build_install_command(self, package_path: Path, install_args: str, 
                              target_dir: str) -> str:
        """
        构建安装命令
        
        Args:
            package_path: 安装包路径
            install_args: 静默参数
            target_dir: 目标目录
        
        Returns:
            完整的安装命令
        """
        if package_path.suffix.lower() == '.msi':
            # MSI安装
            cmd = f'msiexec /i "{package_path}" {install_args}'
            # 添加 /norestart 参数，防止立即重启
            if '/norestart' not in install_args.lower():
                cmd += ' /norestart'
            if target_dir:
                cmd += f' INSTALLDIR="{target_dir}"'
        else:
            # EXE安装
            cmd = f'"{package_path}" {install_args}'
            if target_dir:
                # 检测目录参数格式
                dir_param = self._detect_dir_param_format(install_args)
                
                if dir_param == '/D=':
                    # NSIS格式：/D= 必须是最后一个参数，不带引号
                    cmd += f' {dir_param}{target_dir}'
                elif dir_param == '/DIR=':
                    # Inno Setup格式
                    cmd += f' {dir_param}"{target_dir}"'
                elif 'INSTALLDIR=' in install_args.upper():
                    # 如果参数中已包含INSTALLDIR，不重复添加
                    pass
                else:
                    # 默认格式
                    cmd += f' /D={target_dir}'
        
        return cmd
    
    def _detect_dir_param_format(self, install_args: str) -> str:
        """
        检测目录参数格式
        
        Args:
            install_args: 安装参数
        
        Returns:
            目录参数格式
        """
        install_args_upper = install_args.upper()
        
        if '/VERYSILENT' in install_args_upper:
            # Inno Setup
            return '/DIR='
        elif '/S' in install_args and '/V' in install_args:
            # InstallShield
            return 'INSTALLDIR='
        else:
            # NSIS或默认
            return '/D='
    
    def batch_install(self, app_ids: list, progress_callback=None) -> dict:
        """
        批量安装应用
        
        Args:
            app_ids: 应用ID列表
            progress_callback: 进度回调函数 callback(current, total, app_name, success)
        
        Returns:
            统计字典 {
                'success': 3, 
                'failed': 1, 
                'total': 4,
                'reboot_required': [{'id': 1, 'name': 'App1'}, ...]
            }
        """
        total = len(app_ids)
        success_count = 0
        failed_count = 0
        reboot_required_apps = []  # 需要重启的应用列表
        
        for i, app_id in enumerate(app_ids, 1):
            # 获取应用信息
            if not self.db:
                continue
            
            app = self.db.get_application(app_id)
            if not app:
                continue
            
            app_name = app['name']
            
            if self.logger:
                self.logger.info(f'[{i}/{total}] 正在安装 {app_name}...')
            
            # 执行安装
            success, message = self.install(
                app_id,
                app['package_path'],
                app['install_args'],
                app['final_install_path']
            )
            
            if success:
                success_count += 1
                if self.logger:
                    self.logger.info(f'✓ {app_name} 安装成功')
                
                # 检查是否需要重启
                if '需要重启' in message or 'reboot' in message.lower():
                    reboot_required_apps.append({
                        'id': app_id,
                        'name': app_name
                    })
                    if self.logger:
                        self.logger.info(f'  → {app_name} 需要重启才能完成安装')
            else:
                failed_count += 1
                if self.logger:
                    self.logger.error(f'✗ {app_name} 安装失败: {message}')
            
            # 调用进度回调
            if progress_callback:
                progress_callback(i, total, app_name, success)
            
            # 短暂延迟，避免同时启动太多安装进程
            if i < total:
                time.sleep(1)
        
        return {
            'success': success_count,
            'failed': failed_count,
            'total': total,
            'reboot_required': reboot_required_apps
        }


def reboot_system(delay_seconds: int = 10):
    """
    重启系统
    
    Args:
        delay_seconds: 延迟秒数
    """
    import os
    # Windows重启命令
    os.system(f'shutdown /r /t {delay_seconds}')

