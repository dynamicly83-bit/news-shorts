import os,sys,runpy
os.environ['AW7_END']='278'
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'aw7.py'),run_name='__main__')
