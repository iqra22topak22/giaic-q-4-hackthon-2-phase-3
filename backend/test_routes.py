#!/usr/bin/env python3
"""
Simple test to verify the routes are properly registered.
"""

from app.main import app

def test_routes():
    """Test that the routes are registered in the app."""
    print("Testing Route Registration...")
    print("=" * 50)

    # Check if our routes exist by examining the app routes
    route_paths = [(route.path, getattr(route, 'methods', 'N/A')) for route in app.routes]

    print("All registered routes:")
    for path, methods in route_paths:
        print(f"  - {path} ({methods})")

    print("\nChat-related routes:")
    chat_routes = [(path, methods) for path, methods in route_paths if 'chat' in path.lower()]
    if chat_routes:
        for path, methods in chat_routes:
            print(f"  ✅ {path} ({methods})")
        print("\n✅ Chat endpoint is properly registered!")
        return True
    else:
        print("  ❌ No chat routes found!")
        return False

def test_expected_chat_route():
    """Test that we have the expected chat route."""
    print("\nTesting for expected chat route (/api/{user_id}/chat):")

    expected_path = "/api/{user_id}/chat"
    found_routes = []

    for route in app.routes:
        path = route.path
        if path == expected_path:
            methods = getattr(route, 'methods', 'N/A')
            found_routes.append((path, methods))
            print(f"  ✅ Found: {path} ({methods})")
        elif 'chat' in path.lower():
            methods = getattr(route, 'methods', 'N/A')
            print(f"  ? Potential match: {path} ({methods})")

    if found_routes:
        print(f"\n✅ Expected chat route '{expected_path}' is registered!")
        return True
    else:
        print(f"\n❌ Expected chat route '{expected_path}' not found!")
        return False

if __name__ == "__main__":
    route_test_passed = test_routes()
    expected_test_passed = test_expected_chat_route()

    print("\n" + "=" * 50)
    if route_test_passed and expected_test_passed:
        print("🎉 All route tests passed! Chat endpoint is properly set up.")
    else:
        print("⚠️  Some tests had findings. Please review the output above.")