import uvicorn
import os
import sys
import time
import socket
import threading
import webbrowser

# Ensure all_problem_one_solution is in python path
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

def open_browser_when_ready(host="127.0.0.1", port=8000):
    """Waits for the HTTP port to open, then launches the user's default browser."""
    url = f"http://{host}:{port}"
    for _ in range(40):
        time.sleep(0.4)
        try:
            with socket.create_connection((host, port), timeout=0.5):
                break
        except OSError:
            pass
    print(f"\n[OK] Server is ready! Opening {url} in your browser...")
    try:
        webbrowser.open(url)
    except Exception as e:
        print(f"Could not open browser automatically: {e}")

if __name__ == "__main__":
    print("==================================================================")
    print("  ALL PROBLEM ONE SOLUTION")
    print("  One Simple App To Help Citizens Report Problems To The Right Department")
    print("  Civic Grievance Redressal & Department Routing Engine")
    print("  Starting server on http://127.0.0.1:8000 ...")
    print("==================================================================")

    # Launch browser automatically in background thread
    threading.Thread(target=open_browser_when_ready, daemon=True).start()

    # Run uvicorn server
    uvicorn.run("backend.main:app", host="127.0.0.1", port=8000, reload=False)
