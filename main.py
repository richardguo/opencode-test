"""
AI Knowledge Base System - Main Entry Point
Orchestrates all agents to fetch, analyze, and generate knowledge entries from GitHub Trending
"""
import sys
import time
import argparse
from datetime import datetime
from utils.logger import get_logger, get_system_logger
from config.config_manager import get_config
from agents.github_fetcher_agent import GitHubTrendingFetcher
from agents.project_analyzer_agent import ProjectAnalyzer
from agents.entry_generator_agent import EntryGenerator
from agents.scheduler_agent import SchedulerAgent


class AiknowledgeSystem:
    def __init__(self):
        self.config = get_config()
        self.logger = get_logger('main')
        self.system_logger = get_system_logger()
        self.validation_config = self.config.get_validation_config()
        
        # Initialize agents
        self.fetcher = GitHubTrendingFetcher()
        self.analyzer = ProjectAnalyzer()
        self.generator = EntryGenerator()
        self.scheduler = SchedulerAgent()
    
    def run_single_execution(self) -> bool:
        """Run the complete workflow once"""
        self.system_logger.log_system_start("AI Knowledge Base System Pipeline")
        
        total_start_time = time.time()
        success = True
        
        try:
            # Step 1: Fetch GitHub Trending projects
            self.logger.info("Step 1: Fetching GitHub Trending projects")
            self.system_logger.log_agent_start("GitHub Fetcher")
            
            fetcher_start_time = time.time()
            projects = self.fetcher.execute()
            fetcher_duration = time.time() - fetcher_start_time
            
            self.system_logger.log_agent_end("GitHub Fetcher", fetcher_duration, len(projects) > 0)
            self.logger.info(f"Fetched {len(projects)} projects")
            
            if not projects:
                self.logger.warning("No projects fetched, exiting pipeline")
                return False
            
            # Step 2: Analyze projects
            self.logger.info("Step 2: Analyzing projects")
            self.system_logger.log_agent_start("Project Analyzer")
            
            analyzer_start_time = time.time()
            analyzed_projects = self.analyzer.execute(projects)
            analyzer_duration = time.time() - analyzer_start_time
            
            self.system_logger.log_agent_end("Project Analyzer", analyzer_duration, len(analyzed_projects) > 0)
            self.logger.info(f"Analyzed {len(analyzed_projects)} projects")
            
            if not analyzed_projects:
                self.logger.warning("No successfully analyzed projects, exiting pipeline")
                return False
            
            # Step 3: Generate knowledge entries
            self.logger.info("Step 3: Generating knowledge entries")
            self.system_logger.log_agent_start("Entry Generator")
            
            generator_start_time = time.time()
            output_file = self.generator.execute(analyzed_projects)
            generator_duration = time.time() - generator_start_time
            
            self.system_logger.log_agent_end("Entry Generator", generator_duration, output_file is not None)
            
            # Step 4: Validate results
            self.logger.info("Step 4: Validating results")
            self._validate_results(analyzed_projects, projects)
            
            # Calculate total duration
            total_duration = time.time() - total_start_time
            
            # Log completion statistics
            self.system_logger.log_system_end("AI Knowledge Base System Pipeline", total_duration)
            self.logger.info(f"Pipeline completed successfully in {total_duration:.2f} seconds")
            self.logger.info(f"Output saved to: {output_file}")
            
            success = True
            
        except Exception as e:
            total_duration = time.time() - total_start_time
            self.logger.error(f"Pipeline failed: {e}")
            self.system_logger.log_error("Main Pipeline", e, "Complete workflow execution")
            self.system_logger.log_system_end("AI Knowledge Base System Pipeline", total_duration)
            success = False
        
        return success
    
    def _validate_results(self, analyzed_projects: list, original_projects: list):
        """Validate that results meet the configured requirements"""
        total_projects = len(original_projects)
        successful_analyses = len(analyzed_projects)
        
        # Success rate validation
        required_success_rate = self.validation_config.get('success_rate', 0.95)
        actual_success_rate = successful_analyses / total_projects if total_projects > 0 else 0
        success_rate_met = actual_success_rate >= required_success_rate
        
        # Time limit validation
        required_time_limit = self.validation_config.get('time_limit_minutes', 30)
        # Note: Total duration is calculated in run_single_execution
        
        # Content quality validation (sample check)
        required_quality = self.validation_config.get('content_quality', 0.90)
        quality_met = self._check_content_quality(analyzed_projects) >= required_quality
        
        # Log validation results
        validation_stats = {
            'total_projects': total_projects,
            'successful_analyses': successful_analyses,
            'success_rate': f'{actual_success_rate:.2%}',
            'success_rate_met': success_rate_met,
            'quality_met': quality_met
        }
        self.system_logger.log_statistics('Validation', validation_stats)
        
        # Log warnings if requirements not met
        if not success_rate_met:
            self.logger.warning(f"Success rate {actual_success_rate:.2%} below required {required_success_rate:.2%}")
        
        if not quality_met:
            self.logger.warning(f"Content quality below required {required_quality:.2%}")
    
    def _check_content_quality(self, analyzed_projects: list) -> float:
        """Check content quality by sampling (simplified for demo)"""
        if not analyzed_projects:
            return 0.0
        
        quality_score = 0.0
        missing_data_count = 0
        
        for project in analyzed_projects:
            # Check that required fields are not empty or 'N/A'
            required_fields = ['main_function', 'applicable_scenarios', 'tech_stack', 'comments']
            field_score = 1.0
            
            for field in required_fields:
                value = project.get(field, '')
                if not value or value == 'N/A' or 'Analysis failed' in str(value):
                    field_score *= 0.8  # Penalty for missing/low quality data
                    if value == 'N/A':
                        missing_data_count += 1
            
            quality_score += field_score
        
        avg_quality = quality_score / len(analyzed_projects)
        self.logger.info(f"Content quality score: {avg_quality:.2%} (missing data count: {missing_data_count})")
        
        return avg_quality
    
    def run_scheduled(self):
        """Run the system as a scheduled service"""
        self.logger.info("Starting AI Knowledge Base System (Scheduled Mode)")
        
        def workflow_wrapper():
            self.run_single_execution()
            
        self.scheduler.run_scheduled(workflow_wrapper)
    
    def run_immediate(self):
        """Run the system immediately once"""
        self.logger.info("Starting AI Knowledge Base System (Immediate Mode)")
        success = self.run_single_execution()
        return success


def main():
    """Main entry point with command line argument parsing"""
    parser = argparse.ArgumentParser(description='AI Knowledge Base System')
    parser.add_argument('--mode', choices=['scheduled', 'immediate'], default='immediate',
                        help='Run mode: scheduled (daily at 10:00 AM) or immediate (run once)')
    parser.add_argument('--test', action='store_true',
                        help='Run in test mode with reduced project count')
    parser.add_argument('--check-config', action='store_true',
                        help='Check LLM configuration and exit')
    
    args = parser.parse_args()
    
    # Configuration check mode
    if args.check_config:
        try:
            print("="*50)
            print("LLM Configuration Check")
            print("="*50)
            from utils.deepseek_client import DeepSeekClient, LLM_API_KEY, LLM_API_BASE_URL, LLM_MODEL
            print(f"\nCurrent Configuration:")
            print(f"  API Base URL: {LLM_API_BASE_URL}")
            print(f"  API Key: {'✓ Configured' if LLM_API_KEY else '✗ Not configured'}")
            print(f"  Model: {LLM_MODEL}")
            
            if LLM_API_KEY:
                print(f"\n✓ Configuration is valid")
            else:
                print(f"\n✗ API Key is missing. Please configure LLM_API_KEY in .env file")
                sys.exit(1)
        except Exception as e:
            print(f"\n✗ Configuration check failed: {e}")
            sys.exit(1)
        sys.exit(0)
    
    try:
        system = AiknowledgeSystem()
        
        if args.mode == 'scheduled':
            system.run_scheduled()
        else:
            success = system.run_immediate()
            sys.exit(0 if success else 1)
            
    except KeyboardInterrupt:
        print("\nSystem interrupted by user")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()