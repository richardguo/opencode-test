"""
Project Analyzer Agent
Analyzes GitHub projects to extract key information
"""
import time
from typing import List, Dict, Any
from utils.logger import get_logger
from utils.deepseek_client import get_deepseek_client
from config.config_manager import get_config


class ProjectAnalyzer:
    def __init__(self):
        self.config = get_config()
        self.analysis_config = self.config.get_analysis_config()
        self.logger = get_logger('analyzer')
        
        self.timeout_per_project = self.analysis_config.get('timeout_per_project', 120)
        self.max_summary_length = self.analysis_config.get('max_summary_length', 200)
        
        self.deepseek_client = get_deepseek_client()
    
    def analyze_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze a single GitHub project"""
        project_name = project_data.get('name', 'Unknown')
        
        self.logger.info(f"Analyzing project: {project_name}")
        
        start_time = time.time()
        
        try:
            # Prepare project info for analysis
            project_info = {
                'name': project_name,
                'url': project_data.get('url', ''),
                'description': project_data.get('description', ''),
                'readme': project_data.get('readme', ''),
                'size': project_data.get('size', 0),
                'language': project_data.get('language', 'Unknown')
            }
            
            # Call DeepSeek API to analyze the project
            analysis_result = self.deepseek_client.analyze_github_project(project_info)
            
            # Merge original project data with analysis results
            analyzed_project = {
                **project_data,
                **analysis_result
            }
            
            duration = time.time() - start_time
            
            if duration > self.timeout_per_project:
                self.logger.warning(f"Analysis timeout for {project_name}: {duration:.2f}s")
            else:
                self.logger.info(f"Analyzed {project_name} in {duration:.2f}s")
            
            return analyzed_project
            
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(f"Error analyzing project {project_name}: {e}")
            
            # Return project with error indicators
            return {
                **project_data,
                'main_function': 'Analysis failed',
                'applicable_scenarios': 'N/A',
                'tech_stack': 'N/A',
                'comments': f'Error: {str(e)[:50]}',
                'analysis_error': True
            }
    
    def analyze_projects(self, projects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze multiple GitHub projects"""
        self.logger.info(f"Starting analysis of {len(projects)} projects")
        
        analyzed_projects = []
        success_count = 0
        failure_count = 0
        
        for i, project in enumerate(projects, 1):
            self.logger.info(f"Analyzing project {i}/{len(projects)}: {project.get('name', 'Unknown')}")
            
            try:
                analyzed_project = self.analyze_project(project)
                
                if 'analysis_error' in analyzed_project:
                    failure_count += 1
                else:
                    success_count += 1
                
                analyzed_projects.append(analyzed_project)
                
            except Exception as e:
                self.logger.error(f"Failed to analyze project {i}: {e}")
                failure_count += 1
                
                # Add failed project with error info
                failed_project = {
                    **project,
                    'main_function': 'Analysis failed',
                    'applicable_scenarios': 'N/A',
                    'tech_stack': 'N/A',
                    'comments': f'Error: {str(e)[:50]}',
                    'analysis_error': True
                }
                analyzed_projects.append(failed_project)
        
        # Log statistics
        total_projects = len(projects)
        success_rate = (success_count / total_projects * 100) if total_projects > 0 else 0
        
        self.logger.info(f"Analysis completed: {success_count} successful, {failure_count} failed")
        self.logger.info(f"Success rate: {success_rate:.2f}%")
        
        return analyzed_projects
    
    def validate_analysis(self, analyzed_project: Dict[str, Any]) -> bool:
        """Validate that the analysis meets requirements"""
        required_fields = ['name', 'github_url', 'main_function', 'applicable_scenarios', 'tech_stack', 'comments']
        
        # Check all required fields are present
        if not all(field in analyzed_project for field in required_fields):
            self.logger.warning(f"Project {analyzed_project.get('name', 'Unknown')} missing required fields")
            return False
        
        # Check summary length requirement
        total_length = len(str(analyzed_project.get('main_function', ''))) + \
                      len(str(analyzed_project.get('applicable_scenarios', ''))) + \
                      len(str(analyzed_project.get('tech_stack', ''))) + \
                      len(str(analyzed_project.get('comments', '')))
        
        if total_length > self.max_summary_length:
            self.logger.warning(f"Project {analyzed_project.get('name', 'Unknown')} exceeds max summary length")
            return False
        
        return True
    
    def execute(self, projects: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Main execution method"""
        self.logger.info("Starting project analyzer")
        
        start_time = time.time()
        
        try:
            analyzed_projects = self.analyze_projects(projects)
            
            # Validate analysis results
            valid_projects = []
            validation_errors = 0
            
            for project in analyzed_projects:
                if self.validate_analysis(project):
                    valid_projects.append(project)
                else:
                    validation_errors += 1
            
            duration = time.time() - start_time
            self.logger.info(f"Analysis completed in {duration:.2f} seconds")
            self.logger.info(f"Valid projects: {len(valid_projects)}, validation errors: {validation_errors}")
            
            return valid_projects
            
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(f"Failed to analyze projects: {e}")
            raise