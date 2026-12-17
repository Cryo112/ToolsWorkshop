import runpy

for script in ["1_who_leaves_late.py", "2_housing.py", "3_jobs.py", "4_together.py"]:
    print("=" * 70)
    print("Running", script)
    print("=" * 70)
    runpy.run_path(script, run_name="__main__")

print("Done. Charts are in outputs/ and jobs_charts/")
