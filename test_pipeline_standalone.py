import os
import sys
import asyncio
from dotenv import load_dotenv

# Force loading of .env
load_dotenv()

# Ensure backend directory is in path
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from backend.analysis_engine import analyze_and_plot
from backend.narration_engine import generate_narration
from backend.video_engine import create_video

async def run_test():
    print(">>> STARTING STANDALONE PIPELINE TEST <<<")
    
    # 1. Setup
    csv_path = "House_Price.csv"
    target_col = "Flat_Price"
    language = "Telugu"
    output_dir = "temp"
    
    # Create dummy CSV if not exists
    if not os.path.exists(csv_path):
        print(f"INFO: {csv_path} not found, creating dummy CSV...")
        import pandas as pd
        import numpy as np
        df = pd.DataFrame({
            'Flat_Price': np.random.randint(5000000, 20000000, 100),
            'Area': np.random.randint(800, 3000, 100),
            'BHK': np.random.randint(1, 5, 100)
        })
        df.to_csv(csv_path, index=False)
        print(f"INFO: Dummy CSV created at {csv_path}")

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    print(f"1. Loading {csv_path}...")
    
    # 2. Analysis
    try:
        with open(csv_path, 'rb') as f:
            # Create a dummy object that mimics UploadFile.file
            class DummyFile:
                def __init__(self, f): self.f = f
                def read(self): return self.f.read()
                def seek(self, pos): self.f.seek(pos)
            
            # analyze_and_plot expects a file-like object, pandas read_csv needs text usually or binary
            # The backend passes file.file (spooled temp file). 
            # Let's pass the open file handle directly as pandas.read_csv accepts it.
             
            print(f"2. analyzing target '{target_col}'...")
            top_feats, img_bytes = analyze_and_plot(f, target_col)
            print(f"   Analysis Result: {top_feats}")
            
            if not top_feats:
                print("   ERROR: Analysis failed")
                return

            # Save chart
            chart_path = os.path.join(output_dir, "test_chart.png")
            with open(chart_path, "wb") as cf:
                cf.write(img_bytes.getbuffer())
            print(f"   Chart saved to {chart_path}")

    except Exception as e:
        print(f"   ERROR during analysis: {e}")
        import traceback
        traceback.print_exc()
        return

    # 3. Narration
    print(f"3. Generating Narration in {language}...")
    try:
        audio_path, script = generate_narration(top_feats, target_col, language, output_dir)
        print(f"   Script: {script[:50]}..." if script else "   Script: None")
        print(f"   Audio Path: {audio_path}")
        
        if not audio_path:
            print("   ERROR: Audio generation failed")
            return
            
    except Exception as e:
        print(f"   ERROR during narration: {e}")
        import traceback
        traceback.print_exc()
        return

    # 4. Video
    print(f"4. Creating Video...")
    try:
        video_path = create_video(chart_path, audio_path, output_dir)
        print(f"   Video Path: {video_path}")
        
        if video_path and os.path.exists(video_path):
             print("\n>>> SUCCESS! Video generated successfully! <<<")
             print(f"Open this file to verify: {os.path.abspath(video_path)}")
        else:
             print("   ERROR: Video generation failed")
             
    except Exception as e:
        print(f"   ERROR during video creation: {e}")
        import traceback
        traceback.print_exc()
        return

if __name__ == "__main__":
    asyncio.run(run_test())
