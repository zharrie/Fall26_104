"""Validated menu; domain logic lives in models and manager."""
from pathlib import Path
from models import Undergraduate, Graduate
from manager import GradeManager
from exceptions import GradeError

MENU = """
Student Grade Management (fictional data)
1 List/sort students   2 Find student   3 Add student
4 Remove student      5 Add grade      6 Remove grade
7 Class averages      8 Study assistant 9 Reload data
0 Exit"""

def text(prompt):
    value = input(prompt).strip()
    if not value:
        raise GradeError('Input cannot be empty.')
    return value

def run(data_dir, offline=False, model='qwen3:1.7b', timeout=30):
    manager = GradeManager(Path(data_dir)/'students.json')
    try:
        manager.load()
        print(f'Loaded {len(manager.students)} fictional students.')
    except GradeError as exc:
        print(exc)
    while True:
        try:
            print(MENU)
            choice = input('Choice: ').strip()
            if choice == '0':
                print('Goodbye. All successful changes were saved.'); return
            if choice == '1':
                field = text('Sort by id/name/gpa: ').lower()
                direction = text('Direction asc/desc: ').lower()
                if direction not in ('asc','desc'):
                    raise GradeError('Direction must be asc or desc.')
                for s in manager.ordered(field,direction=='desc'): print(s.summary())
            elif choice == '2': print(manager.find(text('Student ID: ')).display())
            elif choice == '3':
                kind = text('Type u/g: ').lower()
                if kind not in ('u','g'): raise GradeError('Type must be u or g.')
                sid, name = text('Student ID: '), text('Name: ')
                extra = text('Major: ' if kind=='u' else 'Thesis topic: ')
                manager.add((Undergraduate if kind=='u' else Graduate)(sid,name,extra))
                print('Student saved.')
            elif choice == '4':
                sid = text('Student ID: ')
                confirm = text('Type yes to remove: ').lower()
                if confirm == 'yes': manager.remove(sid); print('Student removed.')
                else: print('Cancelled.')
            elif choice == '5':
                sid, course = text('Student ID: '), text('Course code: ')
                score, credits, assessed = text('Score 0-100: '), text('Credits 0.5-30: '), text('Date YYYY-MM-DD: ')
                manager.add_grade(sid,course=course,score=score,credits=credits,assessed_on=assessed)
                print('Grade saved.')
            elif choice == '6':
                manager.remove_grade(text('Student ID: '),text('Course code: ')); print('Grade removed.')
            elif choice == '7': print(manager.class_average())
            elif choice == '8':
                import ai_assistant
                topics = ai_assistant.load_topics(Path(data_dir)/'topics.json')
                sid = text('Selected student ID: ')
                question = input('Question: ')
                print(ai_assistant.ask(question,manager,topics,sid,offline,model,timeout)[0])
            elif choice == '9': manager.load(); print('Student file reloaded.')
            else: print('Invalid choice. Enter a number from 0 to 9.')
        except (GradeError, ValueError) as exc:
            print(f'Error: {exc}')
        except (EOFError, KeyboardInterrupt):
            print('\nGoodbye. All successful changes were saved.'); return
