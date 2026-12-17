"""Execute entire Kepler pipeline; use --demo ONLY for synthetic smoke testing."""
import argparse
from exoplanet_ml.core import run
from exoplanet_ml.deliverables import build_report,build_slides

p=argparse.ArgumentParser(description='NASA Kepler EDA, grouped CV, ML comparison, report and slides')
p.add_argument('--data-file',help='Path to actual NASA DR25 CSV (if already downloaded)')
p.add_argument('--output-dir',default='outputs')
p.add_argument('--demo',action='store_true',help='Synthetic smoke test; metrics NOT NASA results')
p.add_argument('--fast',action='store_true',help='Fewer trees, omit SVC for quick smoke-test')
a=p.parse_args()
r=run(a.data_file,a.output_dir,demo=a.demo,fast=a.fast)
build_report(a.output_dir)
build_slides(a.output_dir)
print('Created:',a.output_dir+'/Technical_Report.docx',a.output_dir+'/Presentation.pptx')
