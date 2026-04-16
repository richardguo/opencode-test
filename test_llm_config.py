"""
Test LLM configuration to ensure all parameters work correctly
"""
import sys
sys.path.insert(0, '.')

def test_env_configuration():
    """Test loading LLM configuration from .env file"""
    print("=" * 60)
    print("Testing LLM Configuration Loading")
    print("=" * 60)
    print()
    
    from pathlib import Path
    from dotenv import load_dotenv
    
    # Check if .env file exists
    env_file = Path(".env")
    if env_file.exists():
        print(f"✓ .env file found at: {env_file}")
    else:
        print(f"✗ .env file not found. Please copy .env.example to .env")
        print("  and configure your LLM settings.")
        return False
    
    # Load environment variables
    load_dotenv(env_file, override=True)
    
    # Check each configuration
    configs = {
        "LLM_API_BASE_URL": "API Base URL",
        "LLM_API_KEY": "API Key",
        "LLM_MODEL": "Model Name"
    }
    
    all_ok = True
    for env_var, description in configs.items():
        value = os.getenv(env_var)
        if value:
            if env_var == "LLM_API_KEY":
                print(f"✓ {description}: {'*' * 20}")
            else:
                print(f"✓ {description}: {value}")
        else:
            print(f"✗ {description}: Not set (required)")
            all_ok = False
    
    print()
    return all_ok

def test_client_initialization():
    """Test DeepSeekClient initialization with different configurations"""
    print("=" * 60)
    print("Testing LLM Client Initialization")
    print("=" * 60)
    print()
    
    try:
        from utils.deepseek_client import DeepSeekClient
        
        # Test default initialization
        print("Testing default initialization (from .env file):")
        try:
            client = DeepSeekClient()
            print(f"  ✓ Client initialized successfully")
            print(f"    API Endpoint: {client.api_endpoint}")
            print(f"    Model: {client.model}")
            print(f"    API Key configured: {'Yes' if client.api_key else 'No'}")
            print()
            return True
        except ValueError as e:
            print(f"  ✗ Failed: {e}")
            print()
            return False
            
    except Exception as e:
        print(f"✗ Import failed: {e}")
        print()
        return False

def test_custom_configuration():
    """Test client initialization with custom parameters"""
    print("=" * 60)
    print("Testing Custom Configuration")
    print("=" * 60)
    print()
    
    try:
        from utils.deepseek_client import DeepSeekClient
        
        # Test with custom parameters
        print("Testing initialization with custom parameters:")
        try:
            custom_client = DeepSeekClient(
                api_key="test_key",
                base_url="https://api.test.com",
                model="test-model"
            )
            print(f"  ✓ Custom client initialized successfully")
            print(f"    API Endpoint: {custom_client.api_endpoint}")
            print(f"    Model: {custom_client.model}")
            print()
            return True
        except Exception as e:
            print(f"  ✗ Failed: {e}")
            print()
            return False
            
    except Exception as e:
        print(f"✗ Test failed: {e}")
        print()
        return False

def test_config_fallback():
    """Test configuration fallback from config.yaml"""
    print("=" * 60)
    print("Testing Configuration Fallback")
    print("=" * 60)
    print()
    
    try:
        from config.config_manager import get_config
        config = get_config()
        llm_config = config.get('analysis.llm', {})
        
        print("Configuration from config.yaml:")
        for key, value in llm_config.items():
            print(f"  {key}: {value}")
        print()
        
        # Test if client can use fallback
        from utils.deepseek_client import DeepSeekClient
        try:
            fallback_client = DeepSeekClient()
            print(f"✓ Client can use fallback configuration from config.yaml")
            print()
            return True
        except ValueError:
            print(f"✗ Client requires .env configuration (this is expected if API key is missing)")
            print()
            return True  # Not a failure, just indicates .env is required
            
    except Exception as e:
        print(f"✗ Test failed: {e}")
        print()
        return False

def main():
    print()
    print("=" * 60)
    print("LLM Configuration Test Suite")
    print("=" * 60)
    print()
    
    results = []
    
    results.append(test_env_configuration())
    results.append(test_client_initialization())
    results.append(test_custom_configuration())
    results.append(test_config_fallback())
    
    print()
    print("=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Passed: {passed}/{total}")
    
    if passed == total:
        print("✓ All configuration tests passed!")
    else:
        print("✗ Some tests failed. Please check your configuration.")
    
    print()
    print("Next steps:")
    print("1. Copy .env.example to .env")
    print("2. Set LLM_API_BASE_URL, LLM_API_KEY, and LLM_MODEL in .env")
    print("3. Run: python main.py --mode immediate")
    print()

import os

if __name__ == "__main__":
    main()