"""Thin entry point. Run with Python 3.9 or newer."""
import argparse
from pathlib import Path
from cli import run

def main():
    parser = argparse.ArgumentParser(description='Fictional Student Grade Management System')
    parser.add_argument('--data-dir', type=Path, default=Path(__file__).resolve().parent/'data')
    parser.add_argument('--offline', action='store_true', help='Never call Ollama')
    parser.add_argument('--model', default='qwen3:1.7b')
    parser.add_argument('--timeout', type=float, default=30)
    args = parser.parse_args()
    import math
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        parser.error('--timeout must be a positive finite number')
    run(args.data_dir,args.offline,args.model,args.timeout)

if __name__ == '__main__':
    main()
