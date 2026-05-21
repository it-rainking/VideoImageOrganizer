#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Video & Image Organizer - Unified Launcher

Launch different versions of the organizer with a simple menu.

Usage:
  python main.py                     # Interactive menu
  python main.py --video-gui         # Launch video GUI (v2.0)
  python main.py --video-cli         # Launch video CLI (v1.0)
  python main.py --video-api         # Launch REST API
  python main.py --image             # Launch image organizer
  python main.py --help              # Show this help
"""

import sys
import subprocess
from pathlib import Path

# Project structure
BASE_DIR = Path(__file__).parent
VIDEO_GUI = BASE_DIR / "src" / "video" / "gui_v2.py"
VIDEO_CLI = BASE_DIR / "src" / "video" / "cli_v1.py"
VIDEO_API = BASE_DIR / "src" / "video" / "api.py"
IMAGE_ORG = BASE_DIR / "src" / "image" / "organizer.py"


def print_banner():
    """Print welcome banner"""
    print("\n" + "=" * 60)
    print("  📹 VIDEO & IMAGE ORGANIZER - Unified Launcher")
    print("  AI-powered semantic categorization with OpenAI CLIP")
    print("=" * 60 + "\n")


def print_menu():
    """Print interactive menu"""
    print("Select an option:\n")
    print("  [1] 🖼️  Video Organizer - GUI v2.0 (RECOMMENDED)")
    print("      Full-featured GUI with tabs, history, exports")
    print()
    print("  [2] 📝 Video Organizer - CLI v1.0")
    print("      Simple command-line version (standalone)")
    print()
    print("  [3] 🌐 Video Organizer - REST API")
    print("      API server with Swagger docs (http://localhost:8000/docs)")
    print()
    print("  [4] 🎨 Image Organizer")
    print("      Optimized for images (10x faster than video)")
    print()
    print("  [5] ℹ️  Show Documentation")
    print()
    print("  [0] ❌ Exit")
    print()


def launch_script(script_path, description):
    """Launch a Python script"""
    print(f"\n🚀 Launching {description}...")
    print(f"   Script: {script_path}")
    print(f"   Press Ctrl+C to stop\n")
    print("-" * 60 + "\n")

    try:
        subprocess.run([sys.executable, str(script_path)], check=True)
    except KeyboardInterrupt:
        print("\n\n⚠️  Stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Error: {e}")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


def show_documentation():
    """Show documentation info"""
    print("\n📚 Documentation:")
    print("-" * 60)
    print(f"  Main README:    {BASE_DIR / 'README.md'}")
    print(f"  Quick Start:    {BASE_DIR / 'docs' / 'guides' / 'QUICK_START.md'}")
    print(f"  Full Docs:      {BASE_DIR / 'docs' / 'README_v2.md'}")
    print(f"  Commands:       {BASE_DIR / 'docs' / 'guides' / 'COMMANDS_CHEATSHEET.md'}")
    print(f"  Image Guide:    {BASE_DIR / 'docs' / 'guides' / 'IMAGE_ORGANIZER_README.md'}")
    print(f"  Changelog:      {BASE_DIR / 'docs' / 'CHANGELOG.md'}")
    print("-" * 60)
    print("\n📝 Online documentation: See README.md for full details\n")


def show_help():
    """Show help message"""
    print(__doc__)


def interactive_menu():
    """Run interactive menu"""
    print_banner()

    while True:
        print_menu()

        try:
            choice = input("Enter your choice [0-5]: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n\n👋 Goodbye!")
            sys.exit(0)

        print()

        if choice == "1":
            launch_script(VIDEO_GUI, "Video Organizer GUI v2.0")
        elif choice == "2":
            launch_script(VIDEO_CLI, "Video Organizer CLI v1.0")
        elif choice == "3":
            launch_script(VIDEO_API, "Video Organizer API Server")
        elif choice == "4":
            launch_script(IMAGE_ORG, "Image Organizer")
        elif choice == "5":
            show_documentation()
        elif choice == "0":
            print("👋 Goodbye!\n")
            sys.exit(0)
        else:
            print("❌ Invalid choice. Please select 0-5.\n")

        print()


def main():
    """Main entry point"""
    # Parse command-line arguments
    if len(sys.argv) > 1:
        arg = sys.argv[1].lower()

        if arg in ["-h", "--help", "help"]:
            show_help()
            sys.exit(0)
        elif arg in ["--video-gui", "-vg"]:
            launch_script(VIDEO_GUI, "Video Organizer GUI v2.0")
        elif arg in ["--video-cli", "-vc"]:
            launch_script(VIDEO_CLI, "Video Organizer CLI v1.0")
        elif arg in ["--video-api", "-va"]:
            launch_script(VIDEO_API, "Video Organizer API Server")
        elif arg in ["--image", "-i"]:
            launch_script(IMAGE_ORG, "Image Organizer")
        elif arg in ["--docs", "-d"]:
            show_documentation()
        else:
            print(f"❌ Unknown option: {arg}")
            print("   Use --help to see available options\n")
            sys.exit(1)
    else:
        # No arguments, show interactive menu
        interactive_menu()


if __name__ == "__main__":
    main()
