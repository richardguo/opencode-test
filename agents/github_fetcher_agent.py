"""
GitHub Trending Fetcher Agent
Fetches AI-related projects from GitHub Trending
"""
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any
import time
import re
from utils.logger import get_logger
from config.config_manager import get_config


class GitHubTrendingFetcher:
    def __init__(self):
        self.config = get_config()
        self.github_config = self.config.get_github_config()
        self.logger = get_logger('github_fetcher')
        
        self.target_count = self.github_config.get('target_count', 20)
        self.exclude_types = self.github_config.get('exclude_types', [])
        self.retry_config = self.github_config.get('retry', {})
        self.retry_interval = self.retry_config.get('interval', 5)
        self.max_attempts = self.retry_config.get('max_attempts', 1)
    
    def _is_ai_related(self, repo_name: str, description: str) -> bool:
        """Check if a repository is AI-related"""
        ai_keywords = [
            'ai', 'artificial intelligence', 'machine learning', 'ml', 'deep learning',
            'neural network', 'nlp', 'natural language processing', 'cv', 'computer vision',
            'transformer', 'llm', 'gpt', 'openai', 'chatgpt', 'stable diffusion',
            'diffusion', 'pytorch', 'tensorflow', 'langchain', 'rag', 'reinforcement learning',
            '机器人', '人工智能', '机器学习', '深度学习', '神经网络', '自然语言处理'
        ]
        
        text = f"{repo_name.lower()} {description.lower()}"
        return any(keyword.lower() in text for keyword in ai_keywords)
    
    def _is_documentation_only(self, repo_name: str, description: str) -> bool:
        """Check if a repository is documentation only"""
        doc_keywords = [
            'documentation', 'docs', 'tutorial', 'guide', 'wiki', 
            '文档', '教程', '指南'
        ]
        
        text = f"{repo_name.lower()} {description.lower()}"
        return any(keyword.lower() in text for keyword in doc_keywords)
    
    def fetch_trending_repositories(self) -> List[Dict[str, Any]]:
        """Fetch trending repositories from GitHub"""
        url = "https://github.com/trending"
        
        ai_projects = []
        attempts = 0
        
        while len(ai_projects) < self.target_count and attempts < self.max_attempts:
            try:
                self.logger.info(f"Fetching GitHub Trending (attempt {attempts + 1})")
                
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
                }
                
                response = requests.get(url, headers=headers, timeout=30)
                response.raise_for_status()
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                repo_articles = soup.find_all('article', class_='Box-row')
                
                for article in repo_articles:
                    if len(ai_projects) >= self.target_count:
                        break
                    
                    repo_data = self._extract_repo_data(article)
                    
                    if repo_data and self._should_include_repo(repo_data):
                        ai_projects.append(repo_data)
                        self.logger.info(f"Fetched: {repo_data['name']}")
                
                if len(ai_projects) < self.target_count:
                    self.logger.warning(f"Only found {len(ai_projects)} AI projects out of {self.target_count} requested")
                    
                if len(ai_projects) >= self.target_count or attempts >= self.max_attempts:
                    break
                    
                time.sleep(self.retry_interval)
                attempts += 1
                
            except Exception as e:
                self.logger.error(f"Error fetching trending repositories: {e}")
                attempts += 1
                if attempts < self.max_attempts:
                    time.sleep(self.retry_interval)
                else:
                    self.logger.error("Max retry attempts reached")
                    return ai_projects
        
        return ai_projects[:self.target_count]
    
    def _extract_repo_data(self, article) -> Dict[str, Any]:
        """Extract repository data from HTML element"""
        try:
            # Get repository name and URL
            repo_link = article.find('h2', class_='h3 lh-condensed')
            if not repo_link:
                return None
            
            anchor = repo_link.find('a')
            if not anchor:
                return None
            
            repo_name = anchor.get_text().strip()
            repo_url = f"https://github.com{anchor.get('href', '')}"
            
            # Get description
            description_element = article.find('p', class_='col-9')
            description = description_element.get_text().strip() if description_element else "No description"
            
            # Get programming language
            language_element = article.find('span', itemprop='programmingLanguage')
            language = language_element.get_text().strip() if language_element else "Unknown"
            
            # Get star count
            stars_element = article.find('a', href=re.compile(r'/stargazers$'))
            stars = stars_element.get_text().strip() if stars_element else "0"
            
            return {
                'name': repo_name,
                'url': repo_url,
                'description': description,
                'language': language,
                'stars': stars
            }
            
        except Exception as e:
            self.logger.error(f"Error extracting repository data: {e}")
            return None
    
    def _should_include_repo(self, repo_data: Dict[str, Any]) -> bool:
        """Check if repository should be included in results"""
        # Check if AI-related
        if not self._is_ai_related(repo_data['name'], repo_data['description']):
            return False
        
        # Check if documentation only
        if self._is_documentation_only(repo_data['name'], repo_data['description']):
            self.logger.info(f"Excluded documentation project: {repo_data['name']}")
            return False
        
        return True
    
    def get_readme_content(self, repo_url: str) -> str:
        """Fetch README content from a repository"""
        try:
            readme_url = f"{repo_url}/blob/main/README.md"
            raw_readme_url = readme_url.replace('github.com', 'raw.githubusercontent.com')
            raw_readme_url = raw_readme_url.replace('/blob/', '/')
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            
            response = requests.get(raw_readme_url, headers=headers, timeout=30)
            
            if response.status_code != 200:
                # Try master branch
                raw_readme_url = raw_readme_url.replace('/main/', '/master/')
                response = requests.get(raw_readme_url, headers=headers, timeout=30)
            
            if response.status_code == 200:
                return response.text[:3000]  # Limit content size
            else:
                self.logger.warning(f"Could not fetch README for {repo_url}")
                return "README not available"
                
        except Exception as e:
            self.logger.error(f"Error fetching README from {repo_url}: {e}")
            return "README not available"
    
    def execute(self) -> List[Dict[str, Any]]:
        """Main execution method"""
        self.logger.info("Starting GitHub Trending fetcher")
        
        start_time = time.time()
        
        try:
            projects = self.fetch_trending_repositories()
            
            # Add README content to each project
            for project in projects:
                project['readme'] = self.get_readme_content(project['url'])
                time.sleep(2)  # Be respectful to GitHub's rate limits
            
            duration = time.time() - start_time
            self.logger.info(f"Successfully fetched {len(projects)} projects in {duration:.2f} seconds")
            
            return projects
            
        except Exception as e:
            duration = time.time() - start_time
            self.logger.error(f"Failed to fetch projects: {e}")
            raise