"""
Knowledge Entry Generator Agent
Generates Markdown knowledge entries from analyzed projects
"""
import os
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any
from utils.logger import get_logger
from config.config_manager import get_config


class EntryGenerator:
    def __init__(self):
        self.config = get_config()
        self.output_config = self.config.get_output_config()
        self.validation_config = self.config.get_validation_config()
        self.logger = get_logger('entry_generator')
        
        self.output_format = self.output_config.get('format', 'markdown')
        self.output_directory = self.output_config.get('directory', './output')
        self.required_fields = self.output_config.get('fields', [])
        self.format_compliance_threshold = self.validation_config.get('format_compliance', 0.98)
    
    def create_output_directory(self) -> Path:
        """Create output directory if it doesn't exist"""
        output_path = Path(self.output_directory)
        output_path.mkdir(parents=True, exist_ok=True)
        return output_path
    
    def generate_markdown_entry(self, project: Dict[str, Any]) -> str:
        """Generate a single Markdown entry for a project"""
        entry = f"## {project.get('name', 'Unknown')}\n\n"
        entry += f"**GitHub:** [{project.get('name', 'Unknown')}](http://{project.get('url', '').replace('https://', '')})\n\n"
        entry += f"**主要功能:** {project.get('main_function', 'N/A')}\n\n"
        entry += f"**适用场景:** {project.get('applicable_scenarios', 'N/A')}\n\n"
        entry += f"**技术栈:** {project.get('tech_stack', 'N/A')}\n\n"
        entry += f"**评论:** {project.get('comments', 'N/A')}\n\n"
        entry += "---\n\n"
        
        return entry
    
    def generate_markdown_document(self, projects: List[Dict[str, Any]]) -> str:
        """Generate a complete Markdown document with all entries"""
        header = f"""# AI 项目知识库

**生成时间:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
**项目总数:** {len(projects)}

---

"""
        
        table_of_contents = "## 目录\n\n"
        for i, project in enumerate(projects, 1):
            table_of_contents += f"{i}. [{project.get('name', 'Unknown')}](#{project.get('name', 'Unknown').lower().replace(' ', '-')})\n"
        
        table_of_contents += "\n---\n\n"
        
        entries = ""
        for project in projects:
            entries += self.generate_markdown_entry(project)
        
        return header + table_of_contents + entries
    
    def validate_markdown_format(self, markdown_content: str, projects: List[Dict[str, Any]]) -> bool:
        """Validate that the Markdown content meets format requirements"""
        # Check header
        if not markdown_content.startswith("# AI 项目知识库"):
            self.logger.error("Markdown header is missing or incorrect")
            return False
        
        # Check for all required fields
        validation_passed = 0
        total_checks = len(projects) * 6  # 6 required fields per project
        
        for project in projects:
            project_name = project.get('name', 'Unknown')
            if project_name in markdown_content:
                validation_passed += 1
            
            if f"**GitHub:**" in markdown_content and project.get('url', '') in markdown_content:
                validation_passed += 1
            
            if f"**主要功能:** {project.get('main_function', 'N/A')}" in markdown_content:
                validation_passed += 1
            
            if f"**适用场景:** {project.get('applicable_scenarios', 'N/A')}" in markdown_content:
                validation_passed += 1
            
            if f"**技术栈:** {project.get('tech_stack', 'N/A')}" in markdown_content:
                validation_passed += 1
            
            if f"**评论:** {project.get('comments', 'N/A')}" in markdown_content:
                validation_passed += 1
        
        compliance_rate = validation_passed / total_checks if total_checks > 0 else 0
        self.logger.info(f"Format compliance rate: {compliance_rate:.2%}")
        
        return compliance_rate >= self.format_compliance_threshold
    
    def save_markdown_file(self, content: str, filename: str) -> str:
        """Save Markdown content to file"""
        try:
            output_path = self.create_output_directory()
            file_path = output_path / filename
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            self.logger.info(f"Markdown file saved: {file_path}")
            return str(file_path)
            
        except Exception as e:
            self.logger.error(f"Failed to save Markdown file: {e}")
            raise
    
    def generate_timestamp_filename(self) -> str:
        """Generate filename with timestamp"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        return f"ai_projects_{timestamp}.md"
    
    def execute(self, projects: List[Dict[str, Any]]) -> str:
        """Main execution method"""
        self.logger.info("Starting knowledge entry generator")
        
        start_time = time.time()
        
        try:
            if not projects:
                self.logger.warning("No projects to generate entries for")
                return ""
            
            # Generate Markdown content
            markdown_content = self.generate_markdown_document(projects)
            
            # Validate format
            if not self.validate_markdown_format(markdown_content, projects):
                self.logger.warning("Markdown content did not meet format compliance threshold")
            
            # Generate filename and save
            filename = self.generate_timestamp_filename()
            file_path = self.save_markdown_file(markdown_content, filename)
            
            duration = time.time() - start_time
            self.logger.info(f"Generated and saved {len(projects)} entries in {duration:.2f} seconds")
            
            return file_path
            
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(f"Failed to generate knowledge entries: {e}")
            raise

import time