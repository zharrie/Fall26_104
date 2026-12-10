"""Print three reproducible study-assistant examples without changing data."""
import argparse
from pathlib import Path
from manager import GradeManager
from ai_assistant import ask, load_topics
from exceptions import GradeError

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--offline',action='store_true')
    args=parser.parse_args()
    data=Path(__file__).resolve().parent/'data'
    try:
        manager=GradeManager(data/'students.json'); manager.load()
        topics=load_topics(data/'topics.json')
    except GradeError as exc:
        print(f'Error: {exc}'); return
    for question in ['Which topics should S-104 review before the final exam?',
                     "Summarise S-102's strengths and weaknesses in one paragraph.",
                     'Which topics should S-999 review?']:
        print('\nQuestion:',question)
        print(ask(question,manager,topics,offline=args.offline)[0])

if __name__=='__main__': main()
