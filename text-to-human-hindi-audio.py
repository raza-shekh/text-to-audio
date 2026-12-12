import asyncio
import os
import sys
from pathlib import Path
import edge_tts

# Ensure Windows console accepts pasted Hindi/Urdu Unicode characters cleanly
if hasattr(sys.stdin, "reconfigure"):
    sys.stdin.reconfigure(encoding="utf-8")
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Resolve the folder containing the .exe (or .py script during testing)
if getattr(sys, 'frozen', False):
    base_dir = Path(sys.executable).parent
else:
    base_dir = Path(__file__).parent

# Look for story.txt in the exact same folder (unless a file is dragged onto the .exe)
text_file_path = Path(sys.argv[1]) if len(sys.argv) > 1 else base_dir / "story.txt"
output_file = base_dir / "output_speech.mp3"

VOICE = "hi-IN-SwaraNeural"

def get_multiline_input() -> str:
    print(f"'{text_file_path.name}' is empty. Paste or type your multi-line text below.")
    print("(Type 'DONE' on a new line and press Enter when finished):\n")
    
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
            
        if line.strip().upper() == "DONE":
            break
        lines.append(line)
        
    return "\n".join(lines).strip()

async def main():
    text = ""

    if text_file_path.exists():
        text = text_file_path.read_text(encoding="utf-8").strip()
    else:
        print(f"Notice: '{text_file_path.name}' not found.")

    # Prompt for multi-line text if file is empty or missing
    if not text:
        text = get_multiline_input()

        if not text:
            print("No text entered. Exiting...")
            input("Press Enter to exit...")
            return

        # Save the full multi-line text to story.txt
        text_file_path.write_text(text, encoding="utf-8")
        print(f"\nSaved text to '{text_file_path.name}'.")

    print("Generating audio...")
    communicate = edge_tts.Communicate(text, VOICE, rate="-3%", pitch="-2Hz")
    await communicate.save(str(output_file))

    print("Playing audio...")
    os.startfile(str(output_file))

if __name__ == "__main__":
    asyncio.run(main())
