#!/usr/bin/env python3
"""
BioAgent Sync Server - Start the multi-device synchronization service
"""

import argparse
import sys
import uvicorn
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

def main():
    parser = argparse.ArgumentParser(description="Start BioAgent Sync Server")
    parser.add_argument("--mode", choices=["api", "web", "combined"], 
                        default="combined", help="Server mode")
    parser.add_argument("--host", default="0.0.0.0", help="Host address")
    parser.add_argument("--port", type=int, default=8000, help="Port number")
    parser.add_argument("--reload", action="store_true", help="Auto-reload on changes")
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("BioAgent Sync Server")
    print("=" * 60)
    print(f"Mode: {args.mode}")
    print(f"Host: {args.host}")
    print(f"Port: {args.port}")
    print("=" * 60)
    
    if args.mode == "api":
        from bioagent.sync.api import app
        uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)
    elif args.mode == "web":
        from bioagent.sync.web_ui import app
        uvicorn.run(app, host=args.host, port=args.port, reload=args.reload)
    else:
        from bioagent.sync.api import app as api_app
        from bioagent.sync.web_ui import app as web_app
        
        api_app.mount("/web", web_app)
        
        print("Combined mode: API on /api/v1/*, Web UI on /web/")
        uvicorn.run(api_app, host=args.host, port=args.port, reload=args.reload)


if __name__ == "__main__":
    main()