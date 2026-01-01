#!/usr/bin/env python3
"""Test script for FinOps Platform."""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_imports():
    """Test all module imports."""
    print("Testing imports...")
    try:
        from src.config import settings, config
        print("✓ Config module")
        
        from src.aws_cost_explorer import AWSCostExplorer
        print("✓ AWS Cost Explorer module")
        
        from src.kubecost import KubecostClient
        print("✓ Kubecost module")
        
        from src.infracost import InfracostClient
        print("✓ Infracost module")
        
        from src.data_processor import CostDataProcessor
        print("✓ Data Processor module")
        
        from src.recommendations import RecommendationEngine
        print("✓ Recommendations module")
        
        from src.alerts import AlertManager
        print("✓ Alerts module")
        
        from src.main import FinOpsPlatform
        print("✓ Main module")
        
        return True
    except Exception as e:
        print(f"✗ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_platform_init():
    """Test platform initialization."""
    print("\nTesting platform initialization...")
    try:
        from src.main import FinOpsPlatform
        platform = FinOpsPlatform()
        print("✓ Platform initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Initialization error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_data_processing():
    """Test data processing."""
    print("\nTesting data processing...")
    try:
        from src.data_processor import CostDataProcessor
        processor = CostDataProcessor()
        
        # Test saving data
        test_data = {'test': 'data', 'cost': 100.0}
        filepath = processor.save_cost_data('test', test_data)
        print(f"✓ Data saved to {filepath}")
        
        # Test loading data
        data = processor.load_cost_data(source='test', days=1)
        print(f"✓ Data loaded: {len(data)} records")
        
        # Test aggregation
        aggregated = processor.aggregate_cost_data(days=1)
        print(f"✓ Data aggregated: total_cost = ${aggregated.get('total_cost', 0):.2f}")
        
        return True
    except Exception as e:
        print(f"✗ Data processing error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_recommendations():
    """Test recommendation engine."""
    print("\nTesting recommendation engine...")
    try:
        from src.data_processor import CostDataProcessor
        from src.recommendations import RecommendationEngine
        
        processor = CostDataProcessor()
        engine = RecommendationEngine(processor)
        
        # Test with sample data
        sample_cost_data = {
            'aws': {
                'total_cost': 1500.0,
                'service_costs': {
                    'EC2': 800.0,
                    'S3': 300.0,
                    'RDS': 400.0
                }
            },
            'kubecost': {
                'total_cost': 500.0,
                'namespace_costs': {
                    'default': 200.0,
                    'production': 300.0
                }
            },
            'infracost': {
                'total_cost': 200.0
            },
            'total_cost': 2200.0
        }
        
        recommendations = engine.generate_recommendations(sample_cost_data)
        print(f"✓ Generated {len(recommendations)} recommendations")
        
        summary = engine.get_recommendations_summary(recommendations)
        print(f"✓ Summary: {summary.get('total_recommendations', 0)} recommendations, "
              f"${summary.get('total_estimated_savings', 0):.2f} estimated savings")
        
        return True
    except Exception as e:
        print(f"✗ Recommendations error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_alerts():
    """Test alert system."""
    print("\nTesting alert system...")
    try:
        from src.data_processor import CostDataProcessor
        from src.alerts import AlertManager
        
        processor = CostDataProcessor()
        alert_manager = AlertManager(processor)
        
        # Test with sample data
        current_data = {
            'total_cost': 6000.0,
            'aws': {'total_cost': 4000.0},
            'kubecost': {'total_cost': 1500.0},
            'infracost': {'total_cost': 500.0}
        }
        
        previous_data = {
            'total_cost': 3000.0,
            'aws': {'total_cost': 2000.0},
            'kubecost': {'total_cost': 800.0},
            'infracost': {'total_cost': 200.0}
        }
        
        alerts = alert_manager.check_and_alert(current_data, previous_data)
        print(f"✓ Generated {len(alerts)} alerts")
        
        return True
    except Exception as e:
        print(f"✗ Alerts error: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run all tests."""
    print("="*60)
    print("FinOps Platform - Test Suite")
    print("="*60)
    
    tests = [
        ("Imports", test_imports),
        ("Platform Initialization", test_platform_init),
        ("Data Processing", test_data_processing),
        ("Recommendations", test_recommendations),
        ("Alerts", test_alerts),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n✗ {name} failed with exception: {e}")
            results.append((name, False))
    
    print("\n" + "="*60)
    print("Test Results Summary")
    print("="*60)
    
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {name}")
    
    all_passed = all(result for _, result in results)
    
    print("="*60)
    if all_passed:
        print("All tests passed! ✓")
        return 0
    else:
        print("Some tests failed. Please review the output above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

