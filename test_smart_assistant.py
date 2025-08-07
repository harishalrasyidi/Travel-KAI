#!/usr/bin/env python3
"""
Test script untuk Smart Travel Assistant dengan Time Understanding
"""

import sys
sys.path.append('.')

def test_time_understanding():
    """Test natural language time parsing"""
    print("🕐 Testing Time Understanding...")
    
    try:
        from multi_tool_agent.agent import understand_time
        
        test_cases = [
            "sekarang",
            "besok",
            "besok pagi",
            "jam 9 pagi", 
            "3 hari lagi",
            "minggu depan",
            "senin",
            "25 Desember 2024",
            "kemarin sore",
            "lusa jam 14:30"
        ]
        
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n{i}. Testing: '{test_case}'")
            result = understand_time(test_case)
            
            print(f"   Status: {result.get('status')}")
            
            if result.get('friendly_message'):
                print(f"   🤖 Agent says: {result['friendly_message']}")
            
            if result.get('parsed_time', {}).get('formatted_time'):
                formatted = result['parsed_time']['formatted_time']
                print(f"   📅 Full: {formatted.get('full')}")
                print(f"   ⏰ Relative: {result['parsed_time'].get('relative_description')}")
            
            if result.get('insights'):
                print(f"   💡 Insights: {', '.join(result['insights'])}")
                
        return True
        
    except Exception as e:
        print(f"❌ Error testing time understanding: {e}")
        return False

def test_enhanced_schedule():
    """Test enhanced schedule with time context"""
    print("\n🚂 Testing Enhanced Schedule Search...")
    
    try:
        from multi_tool_agent.agent import get_train_schedule_with_time
        
        test_cases = [
            ("Jakarta", "Bandung", "besok pagi"),
            ("Surabaya", "Yogyakarta", "3 hari lagi"),
            ("Bandung", "Jakarta", "senin depan")
        ]
        
        for i, (origin, dest, when) in enumerate(test_cases, 1):
            print(f"\n{i}. Testing: {origin} → {dest} ({when})")
            result = get_train_schedule_with_time(origin, dest, when)
            
            print(f"   Status: {result.get('status')}")
            
            if result.get('time_context'):
                time_ctx = result['time_context']
                print(f"   🕐 Time parsed: {time_ctx.get('original_text')}")
                if time_ctx.get('relative_description'):
                    print(f"   ⏰ That's: {time_ctx['relative_description']}")
            
            if result.get('time_suggestions'):
                print(f"   💡 Suggestions: {result['time_suggestions'][0] if result['time_suggestions'] else 'None'}")
                
        return True
        
    except Exception as e:
        print(f"❌ Error testing enhanced schedule: {e}")
        return False

def test_conversational_agent():
    """Test the conversational capabilities"""
    print("\n🤖 Testing Conversational Agent...")
    
    try:
        from multi_tool_agent.agent import root_agent, understand_time
        
        # Test basic time query
        print("1. Testing time query...")
        response = understand_time("besok jam 9 pagi")
        if response.get('friendly_message'):
            print(f"   🗣️ Response: {response['friendly_message']}")
        
        print("\n2. Agent capabilities:")
        print(f"   📛 Name: {root_agent.name}")
        print(f"   🧠 Model: {root_agent.model}")
        print(f"   🔧 Tools: {len(root_agent.tools)} tools available")
        
        for tool in root_agent.tools:
            print(f"      - {tool.__name__}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error testing conversational agent: {e}")
        return False

def test_current_time():
    """Test current time functionality"""
    print("\n⏰ Testing Current Time...")
    
    try:
        from multi_tool_agent.agent import understand_time
        
        result = understand_time("sekarang")
        
        print("📍 Current Time Info:")
        if result.get('current_time'):
            current = result['current_time']
            print(f"   🕐 Time: {current.get('formatted')}")
            print(f"   🌏 Timezone: {current.get('timezone')}")
        
        if result.get('friendly_message'):
            print(f"   🤖 Message: {result['friendly_message']}")
            
        return True
        
    except Exception as e:
        print(f"❌ Error testing current time: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Smart Travel Assistant Test Suite")
    print("=" * 60)
    
    tests = [
        test_time_understanding,
        test_current_time, 
        test_enhanced_schedule,
        test_conversational_agent
    ]
    
    passed = 0
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{len(tests)} passed")
    
    if passed == len(tests):
        print("🎉 All tests passed! Smart assistant is ready!")
    else:
        print("⚠️ Some tests failed. Check the issues above.")
    
    print("\n💡 Example Usage:")
    print("   User: 'Besok mau ke Bandung dari Jakarta'")
    print("   Agent: Uses understand_time('besok') + get_train_schedule_with_time()")
    print("   Result: Smart, contextual response with time awareness!")

if __name__ == "__main__":
    main()
