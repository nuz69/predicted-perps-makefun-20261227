import os, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "PREDICTED.json")
os.makedirs("/output", exist_ok=True)
shutil.copyfile(src, "/output/PREDICTED.json")
