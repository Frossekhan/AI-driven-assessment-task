from index_resume_to_qdrant import index_resume
import sys

if __name__ == '__main__':
    rid = int(sys.argv[1]) if len(sys.argv)>1 else 1
    index_resume(rid)
