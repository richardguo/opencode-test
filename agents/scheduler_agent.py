"""
Scheduler Agent
Handles timing and scheduling of the entire system
"""
import time
from datetime import datetime, timedelta
from typing import Optional, Callable
from utils.logger import get_logger, get_system_logger
from config.config_manager import get_config


class SchedulerAgent:
    def __init__(self):
        self.config = get_config()
        self.schedule_config = self.config.get_schedule()
        self.logger = get_logger('scheduler')
        self.system_logger = get_system_logger()
        
        self.scheduled_time = self.schedule_config.get('time', '10:00')
        self.frequency = self.schedule_config.get('frequency', 'daily')
    
    def get_next_run_time(self) -> datetime:
        """Calculate next run time based on configuration"""
        now = datetime.now()
        hour, minute = map(int, self.scheduled_time.split(':'))
        
        next_run = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        
        # If scheduled time has passed today, schedule for tomorrow
        if next_run <= now:
            next_run += timedelta(days=1)
        
        return next_run
    
    def sleep_until_scheduled_time(self):
        """Sleep until the scheduled time"""
        next_run = self.get_next_run_time()
        now = datetime.now()
        sleep_duration = (next_run - now).total_seconds()
        
        self.logger.info(f"Next scheduled run: {next_run.strftime('%Y-%m-%d %H:%M:%S')}")
        self.logger.info(f"Sleeping for {sleep_duration/3600:.2f} hours until scheduled time")
        
        if sleep_duration > 0:
            time.sleep(sleep_duration)
    
    def is_time_to_run(self) -> bool:
        """Check if it's time to run the system"""
        scheduled_time = self.scheduled_time
        current_time = datetime.now().strftime('%H:%M')
        return current_time == scheduled_time
    
    def execute_workflow(self, workflow_function: Callable[[], None]):
        """Execute the main workflow"""
        self.logger.info("Starting scheduled workflow")
        self.system_logger.log_agent_start("Scheduler")
        
        start_time = time.time()
        success = False
        
        try:
            # Execute the workflow function
            workflow_function()
            success = True
            
        except Exception as e:
            self.logger.error(f"Workflow execution failed: {e}")
            self.system_logger.log_error("Scheduler", e, "Workflow execution")
            
        finally:
            duration = time.time() - start_time
            self.system_logger.log_agent_end("Scheduler", duration, success)
            self.logger.info(f"Workflow completed in {duration:.2f} seconds")
    
    def run_once(self, workflow_function: Callable[[], None]):
        """Run the workflow once immediately"""
        self.logger.info("Running workflow once (immediate execution)")
        self.execute_workflow(workflow_function)
    
    def run_scheduled(self, workflow_function: Callable[[], None]):
        """Run workflow according to schedule"""
        self.logger.info(f"Starting scheduler with {self.frequency} frequency at {self.scheduled_time}")
        
        while True:
            try:
                # Sleep until next scheduled time
                self.sleep_until_scheduled_time()
                
                # Execute workflow when time comes
                self.execute_workflow(workflow_function)
                
                # Schedule for next day
                if self.frequency == 'daily':
                    self.logger.info("Daily run completed, scheduling next run")
                    continue
                else:
                    self.logger.info("Single run completed, exiting scheduler")
                    break
                    
            except KeyboardInterrupt:
                self.logger.info("Scheduler interrupted by user")
                break
            except Exception as e:
                self.logger.error(f"Scheduler error: {e}")
                self.system_logger.log_error("Scheduler", e, "Main scheduler loop")
                
                # Sleep for 1 hour before retry
                time.sleep(3600)
    
    def execute(self):
        """Default execution mode - runs once immediately"""
        pass  # Will be called from main.py