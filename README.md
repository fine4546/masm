# NASM OHS (Overhead Squat) 5명 데이터 분석 프로젝트

## 빠른 실행
```bash
pip install -r requirements.txt
python -m nasm_ohs.cli --inputs /path/to/1.xlsx /path/to/2.xlsx /path/to/3.xlsx /path/to/4.xlsx /path/to/5.xlsx --out outputs
pytest -q
```

## 출력물
- outputs/person_summaries.csv
- outputs/rep_metrics_all.csv
- outputs/person_<id>/*.png
- reports/result_report.md
- reports/algorithm_doc.md
