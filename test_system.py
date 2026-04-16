"""
Quick test script to verify basic system functionality
"""
import sys
sys.path.insert(0, '.')

def test_imports():
    """Test if all modules can be imported"""
    print("Testing imports...")
    try:
        from config.config_manager import get_config
        from agents.scheduler_agent import SchedulerAgent
        from agents.github_fetcher_agent import GitHubTrendingFetcher
        from agents.project_analyzer_agent import ProjectAnalyzer
        from agents.entry_generator_agent import EntryGenerator
        from utils.logger import get_logger
        from utils.deepseek_client import DeepSeekClient
        print("✓ All imports successful")
        return True
    except Exception as e:
        print(f"✗ Import failed: {e}")
        return False

def test_config():
    """Test configuration loading"""
    print("Testing configuration...")
    try:
        from config.config_manager import get_config
        config = get_config()
        
        schedule = config.get_schedule()
        print(f"  Schedule time: {schedule.get('time')}")
        
        github_config = config.get_github_config()
        print(f"  Target count: {github_config.get('target_count')}")
        
        output_config = config.get_output_config()
        print(f"  Output directory: {output_config.get('directory')}")
        
        print("✓ Configuration loaded successfully")
        return True
    except Exception as e:
        print(f"✗ Configuration test failed: {e}")
        return False

def test_logger():
    """Test logger functionality"""
    print("Testing logger...")
    try:
        from utils.logger import get_logger
        logger = get_logger('test')
        logger.info("Test log message")
        print("✓ Logger works correctly")
        return True
    except Exception as e:
        print(f"✗ Logger test failed: {e}")
        return False

def test_deepseek_config():
    """Test DeepSeek client configuration"""
    print("Testing LLM configuration...")
    try:
        from utils.deepseek_client import DeepSeekClient, LLM_API_KEY, LLM_API_BASE_URL, LLM_MODEL
        import os
        
        # Show current configuration
        print(f"  API Base URL: {LLM_API_BASE_URL}")
        print(f"  API Key: {'*' * 20 if LLM_API_KEY else 'Not set'}")
        print(f"  Model: {LLM_MODEL}")
        
        if not LLM_API_KEY:
            print("⚠ LLM_API_KEY not set (this is expected if .env file is not configured)")
            print("  Please copy .env.example to .env and set your API configuration")
            return True  # Not a failure, just missing API key
        
        client = DeepSeekClient()
        print("✓ LLM client initialized successfully")
        print(f"  Using endpoint: {client.api_endpoint}")
        print(f"  Using model: {client.model}")
        return True
    except Exception as e:
        print(f"✗ LLM configuration test failed: {e}")
        return False

def main():
    print("=" * 50)
    print("AI Knowledge Base System - Quick Test")
    print("=" * 50)
    print()
    
    results = []
    
    results.append(test_imports())
    results.append(test_config())
    results.append(test_logger())
    results.append(test_deepseek_config())
    
    print()
    print("=" * 50)
    if all(results):
        print("All tests passed! ✓")
    else:
        print("Some tests failed! ✗")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Copy .env.example to .env")
    print("2. Set your DEEPSEEK_API_KEY in .env file")
    print("3. Run: python main.py --mode immediate")
    print("   Or use: run.bat")

if __name__ == "__main__":
    main()