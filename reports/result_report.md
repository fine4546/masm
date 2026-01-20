# NASM Overhead Squat Assessment (5명 데이터) 결과 보고서

## 개요
- 입력: 3D Motion Capture 좌표 시계열 (1~5.xlsx)
- 목표: **노이즈를 분리/완화**하되, 스쿼트의 반복/깊이/피크 등 **고유 특성은 보존**하면서 NASM OHS 핵심 항목을 정량 출력
- 산출 항목(요구사항):
  - (Anterior) **knees move inward/outward** → 무릎 돌아감 각도(°) (부호 포함)
  - (Lateral) **torso lean forward** → 상체 숙여짐 정도(°) (|pitch|)
  - (Lateral) **low back arch** → 허리 휘어짐 정도(°) (골반-몸통 정렬 각도 proxy)

> 주의: NASM OHS는 원래 “관찰 기반” 프레임워크입니다. 본 프로젝트는 모션캡처로부터 **동작을 각도로 정량화**한 것이며,
> 임계값(예: 10° 이상 등)은 “비교/경향 파악”을 위한 **휴리스틱**입니다.

---

## 노이즈 수준 판정 & 필터 전략
- 파일 1~3: mild noise → **가벼운 스파이크 제거 + 형태 보존 스무딩**
- 파일 4~5: heavy noise → **강한 스파이크 제거 + 칼만(상태공간) 기반 스무딩 + 형태 보존 스무딩**

노이즈 판정은 주요 관절들의 **프레임 간 변화량(고주파 성분)** 대비 **동작 진폭(저주파 성분)** 비율을 이용했습니다.

### 사람별 요약(노이즈/반복/최대값)
|   person |   frames | noise_level   |   noise_score |   n_reps |   torso_lean_max_deg |   lumbar_curve_max_deg |   l_knee_inward_max_deg |   r_knee_inward_max_deg |   l_knee_outward_min_deg |   r_knee_outward_min_deg |
|---------:|---------:|:--------------|--------------:|---------:|---------------------:|-----------------------:|------------------------:|------------------------:|-------------------------:|-------------------------:|
|        1 |      447 | mild          |          0.12 |        5 |                12.25 |                  46.87 |                    4.02 |                    8.07 |                   -13.19 |                    -8.29 |
|        2 |      261 | mild          |          0.23 |        5 |                11.26 |                  40.42 |                    6.13 |                    2.22 |                   -33.88 |                   -31.35 |
|        3 |      309 | mild          |          0.18 |        5 |                11.08 |                  79.7  |                   13.49 |                   17.4  |                   -16.89 |                   -16.64 |
|        4 |      309 | heavy         |          0.49 |        5 |                33.75 |                  89.4  |                   13.47 |                   17.12 |                   -21.64 |                   -18.41 |
|        5 |      365 | heavy         |          0.83 |        5 |                28.45 |                  69.27 |                   15.95 |                    4.05 |                   -10.69 |                   -21.25 |

---

## 사람별 REP 결과 (각도 출력)
표의 무릎 값은 **각 rep의 bottom frame(최저점)** 기준입니다.
상체/허리는 rep 구간 내 **최대값(peak)** 입니다.


### Person 1
|   rep |   bottom_frame |   l_knee_bottom_deg |   r_knee_bottom_deg |   torso_lean_peak_deg |   lumbar_curve_peak_deg | flags                                                       |
|------:|---------------:|--------------------:|--------------------:|----------------------:|------------------------:|:------------------------------------------------------------|
|     1 |             46 |                3.22 |                3.87 |                 12.01 |                   43.8  | excessive_torso_lean,excessive_low_back_curve               |
|     2 |            161 |               -0.98 |                0.91 |                  8.22 |                   43.92 | excessive_low_back_curve                                    |
|     3 |            250 |               -7.42 |               -5.52 |                 12.25 |                   46.87 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     4 |            331 |                0.65 |                1.29 |                  8.29 |                   31.35 | ok                                                          |
|     5 |            418 |               -2.8  |               -6.77 |                  6.74 |                   42.83 | knees_outward,excessive_low_back_curve                      |

### Person 2
|   rep |   bottom_frame |   l_knee_bottom_deg |   r_knee_bottom_deg |   torso_lean_peak_deg |   lumbar_curve_peak_deg | flags                                  |
|------:|---------------:|--------------------:|--------------------:|----------------------:|------------------------:|:---------------------------------------|
|     1 |             19 |              -15.01 |              -17.28 |                  9.37 |                   40.42 | knees_outward,excessive_low_back_curve |
|     2 |             79 |              -24.52 |              -23.7  |                 11.26 |                   33.88 | knees_outward,excessive_torso_lean     |
|     3 |            137 |              -28.51 |              -31.11 |                 10.56 |                   33.92 | knees_outward,excessive_torso_lean     |
|     4 |            192 |              -33.59 |              -26.66 |                 11.12 |                   33.97 | knees_outward,excessive_torso_lean     |
|     5 |            243 |              -29.07 |              -25    |                  9.93 |                   40.04 | knees_outward,excessive_low_back_curve |

### Person 3
|   rep |   bottom_frame |   l_knee_bottom_deg |   r_knee_bottom_deg |   torso_lean_peak_deg |   lumbar_curve_peak_deg | flags                                                                    |
|------:|---------------:|--------------------:|--------------------:|----------------------:|------------------------:|:-------------------------------------------------------------------------|
|     1 |             29 |              -16.49 |               -9.96 |                  6.42 |                   79.7  | knees_outward,excessive_low_back_curve                                   |
|     2 |             98 |              -11.06 |               -2.55 |                  7.83 |                   40.73 | knees_outward,excessive_low_back_curve                                   |
|     3 |            155 |              -16.89 |               -8.65 |                  9.19 |                   29.34 | knees_outward                                                            |
|     4 |            216 |                8.83 |              -12.77 |                 11.08 |                   40.4  | knees_inward,knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     5 |            287 |              -15.94 |               -9.44 |                  9.13 |                   22.87 | knees_outward                                                            |

### Person 4
|   rep |   bottom_frame |   l_knee_bottom_deg |   r_knee_bottom_deg |   torso_lean_peak_deg |   lumbar_curve_peak_deg | flags                                                       |
|------:|---------------:|--------------------:|--------------------:|----------------------:|------------------------:|:------------------------------------------------------------|
|     1 |             30 |              -16.49 |               -9.77 |                 26.6  |                   83.48 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     2 |             93 |              -12.3  |               -6.7  |                 19.38 |                   88.47 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     3 |            155 |              -19.47 |              -14.41 |                 33.75 |                   84.74 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     4 |            216 |                6.15 |                4.18 |                 27.15 |                   89.4  | knees_inward,excessive_torso_lean,excessive_low_back_curve  |
|     5 |            284 |               -9.7  |               -5.43 |                 20.07 |                   89.4  | knees_outward,excessive_torso_lean,excessive_low_back_curve |

### Person 5
|   rep |   bottom_frame |   l_knee_bottom_deg |   r_knee_bottom_deg |   torso_lean_peak_deg |   lumbar_curve_peak_deg | flags                                                       |
|------:|---------------:|--------------------:|--------------------:|----------------------:|------------------------:|:------------------------------------------------------------|
|     1 |             39 |               -9.55 |              -20.45 |                 28.45 |                   69.27 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     2 |            128 |               -4.41 |              -14.57 |                 24.41 |                   64.16 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     3 |            200 |               -8.74 |              -17.57 |                 21.35 |                   62.07 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     4 |            275 |               -1.82 |              -20.5  |                 25.05 |                   47.07 | knees_outward,excessive_torso_lean,excessive_low_back_curve |
|     5 |            342 |               -8.19 |              -19.47 |                 17.58 |                   55.06 | knees_outward,excessive_torso_lean,excessive_low_back_curve |

---

## 비교(가장 큰 문제 경향)

### (비교) 무릎 Inward(+값) 최대 순위

|   person |   max_inward |   l_knee_inward_max_deg |   r_knee_inward_max_deg |
|---------:|-------------:|------------------------:|------------------------:|
|        3 |        17.4  |                   13.49 |                   17.4  |
|        4 |        17.12 |                   13.47 |                   17.12 |
|        5 |        15.95 |                   15.95 |                    4.05 |
|        1 |         8.07 |                    4.02 |                    8.07 |
|        2 |         6.13 |                    6.13 |                    2.22 |

### (비교) 무릎 Outward(−값) 최대(가장 음수) 순위

|   person |   min_outward |   l_knee_outward_min_deg |   r_knee_outward_min_deg |
|---------:|--------------:|-------------------------:|-------------------------:|
|        2 |        -33.88 |                   -33.88 |                   -31.35 |
|        4 |        -21.64 |                   -21.64 |                   -18.41 |
|        5 |        -21.25 |                   -10.69 |                   -21.25 |
|        3 |        -16.89 |                   -16.89 |                   -16.64 |
|        1 |        -13.19 |                   -13.19 |                    -8.29 |

### (비교) 상체 숙여짐(|pitch|) 최대 순위

|   person |   torso_lean_max_deg |
|---------:|---------------------:|
|        4 |                33.75 |
|        5 |                28.45 |
|        1 |                12.25 |
|        2 |                11.26 |
|        3 |                11.08 |

### (비교) 허리 휘어짐(곡률 proxy) 최대 순위

|   person |   lumbar_curve_max_deg |
|---------:|-----------------------:|
|        4 |                  89.4  |
|        3 |                  79.7  |
|        5 |                  69.27 |
|        1 |                  46.87 |
|        2 |                  40.42 |
