import argparse
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description="Ship CLI")
    parser.add_argument('--version', action='version', version='Ship CLI 1.0')
    parser.add_argument('command', nargs='?', default='ship',choices=['ship', 'check', 'open'], help='Command to execute')
    parser.add_argument('--private', action='store_true', help='Create private repository')
    args = parser.parse_args()

    if args.command=='check': 
        print(f"Checking the file:")
    elif args.command=='open':
        print(f"Opening the site:")
    else:
        print(f"Executing the ship command with private={args.private}")
    


if __name__ == "__main__":
    main()