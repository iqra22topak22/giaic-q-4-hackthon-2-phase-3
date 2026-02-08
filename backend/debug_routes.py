from main import app

print("Debug: Checking routes in the app")
print(f"App type: {type(app)}")
print(f"Number of routes: {len(app.routes)}")

print("\nAll routes:")
for i, route in enumerate(app.routes):
    print(f"{i}: {getattr(route, 'path', 'NO_PATH_ATTR')} - {type(route)}")

print("\nLooking for chat routes:")
for route in app.routes:
    if hasattr(route, 'path') and 'chat' in route.path.lower():
        print(f"Chat route found: {route.path}")
        if hasattr(route, 'methods'):
            print(f"Methods: {route.methods}")
        break
else:
    print("No chat route found")