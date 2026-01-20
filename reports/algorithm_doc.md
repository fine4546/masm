# 알고리즘 설명 문서 (노이즈 분리 + 특성 보존 중심)

## 핵심 목표
1. **노이즈(스파이크/고주파 흔들림/결측)**를 분리·완화한다.
2. 스쿼트의 고유 특성(반복 수, 바닥점 위치, 깊이, 피크 타이밍)을 **가능한 보존**한다.
3. NASM OHS 항목을 **각도(°)** 로 정량화해 출력한다.

---

## 전체 처리 순서도 (Flowchart)

```mermaid
flowchart TD
  A[입력: xlsx 좌표 시계열] --> B[기초 전처리\n- trailing NaN trim\n- 정렬\n- 결측 보간(필요시)]   
  
  B --> C[노이즈 수준 판정\nnoise_score = 고주파/저주파 비율]   
  
  C -->|mild| D1[필터(가볍게)\n1) Hampel(약)\n2) Savitzky-Golay]
  C -->|heavy| D2[필터(강하게)\n1) Hampel(강)\n2) Kalman(상태공간)\n3) Savitzky-Golay]   
  
  D1 --> E[Rep 분할\nwaist_y 최저점(bottom) 검출]
  D2 --> E   
  
  E --> F[프레임별 각도 계산\n- 무릎 inward/outward\n- 상체 lean(|pitch|)\n- 허리 curve proxy]   
  
  F --> G[Rep별 요약값\n- knee: bottom frame\n- torso/lowback: rep 내 peak]   

  G --> H[출력\n- CSV\n- 그래프\n- 보고서]
```

---

## 1) 전처리(결측/정렬) 정책
- **trailing NaN**: 센서가 마지막 구간에서 끊기며 생긴 결측은 “추정”하지 않고 **잘라냄(trim)**  
  → 가짜 동작을 만들지 않도록 하기 위함
- 내부 결측이 존재한다면: **선형 보간**(짧은 구간)으로만 연결  
  → 장시간 결측은 결과 신뢰도가 떨어지므로 보고서에서 경고하도록 설계 가능

---

## 2) 노이즈 수준 판정 (mild vs heavy)
관절 좌표의
- 고주파 성분: |Δx|의 상위 분위수(p90)
- 저주파 성분(동작 진폭): |x - median(x)|의 상위 분위수(p90)

를 이용해
- noise_score = p90(|Δx|) / p90(|x-median(x)|)

으로 정의하고, 일정 임계(예: 0.35) 이상이면 heavy로 분류합니다.

---

## 3) 필터 설계

### 3-1) Hampel Filter (스파이크 제거, 형태 보존)
- 창(window) 주변의 중앙값(median)과 MAD 기반으로 튀는 값만 교체
- 이동평균처럼 전체를 흐리게 하지 않아서, 바닥점/피크 위치를 덜 왜곡합니다.

### 3-2) Kalman Smoother (heavy 데이터에서만)
heavy 노이즈는 단순 스무딩으로는
- 과도한 평탄화(동작 깊이 축소)
- 바닥점 위치 이동

Kalman은
- 상태: [pos, vel]
- 관측: pos

움직임은 연속적이라는 물리 가정을 넣고, 측정 노이즈가 큰 경우에도
동작의 큰 흐름(저주파)을 유지하면서 고주파 흔들림을 줄입니다.

### 3-3) Savitzky–Golay (마무리 스무딩)
- 국소 구간을 다항식으로 피팅하여 스무딩
- moving average 대비 **피크/곡률 보존**이 상대적으로 좋음

---

## 4) Rep(반복) 분할
- 필터링된 waist_y에서 **국소 최저점**을 후보로 잡고,
- 주변 구간의 최대값 대비 ‘prominence’를 계산하여
  작은 흔들림은 제외하고 진짜 squat bottom만 남깁니다.

---

## 5) NASM OHS 각도 산출 정의

### (Anterior) 무릎 inward/outward
- 전면(x–y)에서 hip–knee–ankle 내각 θ 계산
- dev = 180 - θ (°)
- 중심선(hip_mid_x) 기준으로 knee가 더 안쪽이면 + (inward), 바깥이면 − (outward)

### (Lateral) 상체 숙여짐(torso lean)
- 측면(y–z)에서 waist→torso 벡터의 pitch
- 값의 부호는 좌표계 정의에 따라 달라질 수 있으므로, **평가에는 |pitch| 사용**

### (Lateral) 허리 휘어짐(low back arch proxy)
- hip_mid→waist 벡터와 waist→torso 벡터 사이의 각도(측면 y–z)
- 두 벡터의 y성분이 음수이면 방향을 뒤집어 “위쪽”을 맞추고
- curve = min(angle, 180-angle) 로 “휘어짐 크기”만 사용

---

## 6) 출력 규칙
- knee: rep별 bottom 프레임 값
- torso / low-back: rep 구간 내 peak
- CSV + 그래프 

