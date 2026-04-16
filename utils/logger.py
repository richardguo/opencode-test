"""
Logger Module
Provides centralized logging for the AI Knowledge Base system
"""
import logging
import os
from pathlib import Path
from datetime import datetime
from typing import Optional


class SystemLogger:
    def __init__(self, log_dir: str = "./logs"):
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        self.loggers = {}
        self._setup_loggers()
    
    def _setup_loggers(self):
        """Setup loggers for different components"""
        components = ['scheduler', 'github_fetcher', 'analyzer', 'entry_generator', 'main', 'system']
        
        for component in components:
            logger = logging.getLogger(f'aikb.{component}')
            logger.setLevel(logging.INFO)
            
            # Clear existing handlers
            logger.handlers.clear()
            
            # File handler
            log_file = self.log_dir / f'{component}_{datetime.now().strftime("%Y%m%d")}.log'
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            file_handler.setLevel(logging.INFO)
            
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            # Formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            logger.addHandler(file_handler)
            logger.addHandler(console_handler)
            
            self.loggers[component] = logger
    
    def get_logger(self, component: str) -> logging.Logger:
        """Get logger for specific component"""
        if component not in self.loggers:
            logger = logging.getLogger(f'aikb.{component}')
            logger.setLevel(logging.INFO)
            self.loggers[component] = logger
        return self.loggers[component]
    
    def log_system_start(self, message: str):
        """Log system start event"""
        self.get_logger('system').info(f"SYSTEM START: {message}")
    
    def log_system_end(self, message: str, duration: float):
        """Log system end event with duration"""
        self.get_logger('system').info(f"SYSTEM END: {message} (Duration: {duration:.2f}s)")
    
    def log_agent_start(self, agent_name: str):
        """Log agent start event"""
        logger = self.get_logger('scheduler' if agent_name == 'Scheduler' else agent_name.lower().replace(' ', '_'))
        logger.info(f"AGENT START: {agent_name}")
    
    def log_agent_end(self, agent_name: str, duration: float, success: bool):
        """Log agent end event with status"""
        logger = self.get_logger('scheduler' if agent_name == 'Scheduler' else agent_name.lower().replace(' ', '_'))
        status = "SUCCESS" if success else "FAILED"
        logger.info(f"AGENT END: {agent_name} - {status} (Duration: {duration:.2f}s)")
    
    def log_error(self, component: str, error: Exception, context: Optional[str] = None):
        """Log error with context"""
        logger = self.get_logger('system')
        msg = f"ERROR in {component}: {str(error)}"
        if context:
            msg += f" | Context: {context}"
        logger.error(msg, exc_info=True)
    
    def log_statistics(self, component: str, stats: dict):
        """Log statistical information"""
        logger = self.get_logger('system')
        stats_str = ', '.join([f"{k}: {v}" for k, v in stats.items()])
        logger.info(f"STATISTICS [{component}]: {stats_str}")


# Global logger instance
_logger_instance = None

def get_logger(component: str = 'system') -> logging.Logger:
    """Get global logger instance"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = SystemLogger()
    return _logger_instance.get_logger(component)

def get_system_logger() -> SystemLogger:
    """Get system logger instance"""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = SystemLogger()
    return _logger_instance