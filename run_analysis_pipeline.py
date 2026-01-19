"""
Master Analysis Pipeline

Orchestrates the complete Python linguistic analysis workflow.
Executes Etapas 1-7 sequentially monitoring for errors.
"""

import subprocess
import sys
import time
from pathlib import Path

# Configuration
SCRIPTS = [
    "1_load_and_validate.py",
    "2_text_preprocessing.py",
    "3_feature_extraction.py",
    "4_exploratory_analysis.py",
    "5_interpretable_modeling.py",
    "6_results_interpretation.py",
    "7_conclusions_recommendations.py"
]

OUTPUT_DIR = Path("analysis_output")

def run_script(script_name):
    """Execute a python script and return success status."""
    print("\n" + "#" * 80)
    print(f"EXECUTING: {script_name}")
    print("#" * 80 + "\n")
    
    start_time = time.time()
    
    try:
        # Run script using current python executable
        result = subprocess.run(
            [sys.executable, script_name],
            check=True,
            text=True,
            capture_output=False  # Let output stream to console
        )
        
        duration = time.time() - start_time
        print(f"\n✓ {script_name} completed in {duration:.1f} seconds")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"\n✗ Error executing {script_name}")
        print(f"  Exit code: {e.returncode}")
        return False
    except Exception as e:
        print(f"\n✗ Unexpected error executing {script_name}: {e}")
        return False

def main():
    print("=" * 80)
    print("PYTHON LINGUISTIC ANALYSIS PIPELINE")
    print("=" * 80)
    print(f"Scripts to execute: {len(SCRIPTS)}")
    
    # Ensure output directory exists
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    total_start = time.time()
    success_count = 0
    
    for script in SCRIPTS:
        if run_script(script):
            success_count += 1
        else:
            print("\n" + "!" * 80)
            print(f"PIPELINE STOPPED AT {script}")
            print("Please fix the error and try again.")
            print("!" * 80)
            sys.exit(1)
    
    total_duration = time.time() - total_start
    
    print("\n" + "=" * 80)
    print("PIPELINE COMPLETED SUCCESSFULLY ✓")
    print("=" * 80)
    print(f"Total duration: {total_duration/60:.1f} minutes")
    print(f"Output directory: {OUTPUT_DIR.absolute()}")
    print(f"Final Report: {OUTPUT_DIR / 'RELATORIO_FINAL_REVIEWS_RECOMPRA.md'}")

if __name__ == "__main__":
    main()
