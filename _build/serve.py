"""Kept so old shortcuts keep working: runs the site's server (server.py in the project folder).
Usage: python _build/serve.py [port]"""
import os, runpy, sys

sys.argv[0] = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server.py")
runpy.run_path(sys.argv[0], run_name="__main__")
