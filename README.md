# STM32 Final Project

## 1. 프로젝트 개요

- 과목: 마이크로컨트롤러
- 소속: 한경국립대학교 전자공학과
- 작성자: 유준수
- MCU: STM32F103RB
- 프로젝트명: ADC-DMA 기반 PWM 제어 및 시스템 모니터링

본 프로젝트는 타이머 기반 ADC 샘플링과 DMA를 이용한 데이터 처리, PWM 출력 제어, UART 통신 및 IWDG를 이용한 시스템 복구 기능을 통합하여 구현하는 것을 목적으로 한다.

수업에서 제공된 ADC 타이머 트리거 DMA 예제를 기반으로 기능을 확장하였으며, Proteus 시뮬레이션과 실제 하드웨어 측정을 통해 동작을 검증하였다.

## 2. 개발 환경

- STM32 NUCLEO-F103RB
- STM32CubeMX
- Visual Studio Code
- PlatformIO
- STM32 HAL Library
- Proteus (STM32F103C8 모델)
- Analog Discovery 2
- WaveForms
- Git / GitHub

## 3. 과제 요구사항 및 구현 결과

| 항목 | 요구사항 | 구현 결과 |
|---|---|---|
| ADC | 채널당 1kHz 이상 | 2채널, 각각 1kHz |
| PWM | 20kHz | TIM1 기반 20kHz |
| UART | 115200bps | USART2, 8N1 |
| DMA | 추가 주변장치 | ADC 원형 버퍼 |
| GPIO | 추가 주변장치 | LED 및 측정 신호 출력 |
| IWDG | 추가 주변장치 | 시스템 리셋 및 복구 |

## 4. 시스템 동작 구조

    TIM3 (1kHz)
         |
         v
    ADC1 (PA0, PA1)
         |
         v
    DMA Circular Buffer
         |
         v
    HT / TC Callback
         |
         v
    채널별 평균값 계산
         |
         +----> TIM1 PWM 출력 (20kHz)
         |
         +----> USART2 데이터 출력
         |
         +----> GPIO 상태 표시

    IWDG : 프로그램 이상 발생 시 시스템 리셋

## 5. 핀 매핑

| 핀 | 기능 |
|---|---|
| PA0 | ADC Channel 0 |
| PA1 | ADC Channel 1 |
| PA2 | USART2 TX |
| PA3 | USART2 RX |
| PA5 | 상태 표시 LED |
| PA8 | TIM1 CH1 PWM 출력 |
| PB5 | DMA 완료 콜백 측정 신호 |
| GND | 공통 접지 |

ADC 입력 전압은 0~3.3V 범위로 제한한다.

## 6. 주변장치 설정 및 동작 원리

### 6.1 ADC 및 TIM3

- ADC 해상도: 12bit
- ADC 변환 범위: 0~4095
- ADC 채널: 2개
- TIM3 TRGO 기반 외부 트리거
- TIM3 입력 클럭: 72MHz
- Prescaler: 71
- ARR: 999

샘플링 주파수:

    Fs = 72,000,000 / ((71 + 1) × (999 + 1))
       = 1,000Hz

타이머 트리거 한 번에 두 채널을 순차적으로 변환하므로 채널당 샘플링 주파수는 1kHz이다.

### 6.2 DMA

- DMA1 Channel 1
- Peripheral to Memory
- Circular Mode
- Half Word 전송
- Peripheral Increment: Disable
- Memory Increment: Enable
- 전체 버퍼 크기: 128개 ADC 변환값

Half Transfer 및 Transfer Complete 콜백에서 각각 채널당 32개의 샘플을 평균 처리한다.

DMA를 사용하여 CPU가 매 ADC 변환 결과를 직접 읽어야 하는 부담을 줄였다.

### 6.3 PWM 및 TIM1

- TIM1 입력 클럭: 72MHz
- Prescaler: 0
- ARR: 3599
- 출력 핀: PA8

PWM 주파수:

    Fpwm = 72,000,000 / ((0 + 1) × (3599 + 1))
         = 20,000Hz

PWM 주기:

    T = 1 / 20,000
      = 50us

ADC Channel 0의 평균값을 이용하여 PWM 듀티비를 제어한다.

    CCR = ADC0 × 3600 / 4095

    Duty(%) = CCR / 3600 × 100

ADC 입력 전압이 증가하면 PWM 듀티비도 증가하도록 구현하였다.

### 6.4 UART

- USART2
- Baud Rate: 115200bps
- Data Bits: 8
- Parity: None
- Stop Bits: 1
- 데이터 출력 주기: 100ms

UART를 통해 다음 데이터를 출력한다.

- ADC Channel 0 평균값
- ADC Channel 1 평균값
- PWM 비교 레지스터 설정값
- DMA Half Transfer 발생 횟수
- DMA Transfer Complete 발생 횟수

### 6.5 GPIO

PA5의 LED를 이용하여 프로그램의 동작 상태를 확인한다.

PB5는 DMA Transfer Complete 콜백이 실행될 때마다 출력 상태를 반전하도록 설정하였다.

DMA 전체 버퍼는 64회의 2채널 스캔으로 구성되므로 완료 콜백의 발생 간격은 64ms이다.

PB5 출력 신호의 이론적인 주기는 128ms이며, 이를 이용하여 ADC 샘플링 주파수를 간접적으로 검증하였다.

### 6.6 IWDG

Independent Watchdog을 이용하여 프로그램이 정상적으로 동작하지 않을 경우 시스템을 리셋하도록 구현하였다.

- Prescaler: 64
- Reload: 1249
- 공칭 LSI 주파수: 40kHz

이론적인 리셋 대기 시간:

    Timeout = 64 × (1249 + 1) / 40,000
            = 약 2초

정상 동작 시에는 main 루프에서 Watchdog을 지속적으로 갱신한다.

실험에서는 실행 후 5초가 지나면 Watchdog 갱신을 의도적으로 중단하여 시스템 리셋 여부를 확인하였다.

## 7. 실제 하드웨어 측정 결과

Analog Discovery 2와 WaveForms를 이용하여 PWM 출력 및 DMA 완료 콜백 신호를 측정하였다.

### 7.1 PWM 측정

- PWM 주파수: 약 20kHz
- PWM 주기: 약 50us

### 7.2 ADC 입력 전압에 따른 PWM 듀티비

| ADC 입력 전압 | 이론 듀티비 | 측정 듀티비 |
|---|---:|---:|
| 0.5V | 15.15% | 약 16.0% |
| 1.0V | 30.30% | 31.39% |
| 1.5V | 45.45% | 약 46.5% |
| 2.0V | 60.61% | 61.22% |
| 2.5V | 75.76% | 76.36% |

입력 전압이 증가함에 따라 PWM 듀티비가 증가하는 것을 확인하였다.

### 7.3 ADC 샘플링 검증

- PB5 출력 주기: 약 128ms
- DMA 완료 콜백 발생 간격: 약 64ms
- 전체 버퍼당 채널별 샘플 수: 64개

    Fs = 64 / 0.064
       = 1000Hz

DMA 완료 콜백의 출력 신호를 통해 채널당 1kHz의 ADC 샘플링 동작을 간접적으로 확인하였다.

### 7.4 UART 검증

시리얼 모니터를 통해 ADC 측정값, PWM 설정값 및 DMA 이벤트 횟수가 정상적으로 출력되는 것을 확인하였다.

다만 AD2를 이용한 UART 물리 신호의 직접 측정에는 성공하지 못하였다.

### 7.5 IWDG 검증

실제 STM32 보드에서 다음 메시지를 확인하였다.

    IWDG TEST: STOP REFRESH
    IWDG RESET DETECTED!

이를 통해 Watchdog 갱신 중단에 따른 시스템 리셋이 발생하는 것을 확인하였다.

## 8. Proteus 시뮬레이션

실제 사용한 STM32F103RB 대신 Proteus의 STM32F103C8 모델을 이용하여 시뮬레이션을 진행하였다.

### 실행 방법

1. proteus 폴더의 .pdsprj 파일을 실행한다.
2. STM32 MCU의 속성 창을 연다.
3. Program File에 firmware.elf 파일을 지정한다.
4. 시뮬레이션 모델의 OSC Frequency를 72000000으로 설정한다.
5. Clock Scale을 Off로 설정한다.
6. 시뮬레이션을 실행한다.
7. 가변저항을 조절하며 PWM 및 UART 출력을 확인한다.

OSC Frequency 설정은 시뮬레이션에서 목표 PWM 주파수를 얻기 위해 적용한 설정이며, 실제 보드의 외부 클럭 설정과는 구분된다.

### 시뮬레이션 결과

| 항목 | 결과 |
|---|---|
| ADC 입력 변화 | 확인 |
| PWM 20kHz 출력 | 확인 |
| PWM 듀티비 변화 | 확인 |
| DMA 완료 콜백 | 확인 |
| UART 데이터 출력 | 확인 |
| IWDG 리셋 메시지 | 확인하지 못함 |

IWDG 리셋 메시지는 실제 하드웨어에서는 확인하였으나 Proteus에서는 확인하지 못하였다. 정확한 원인은 규명하지 못했으며, 시뮬레이션과 실제 하드웨어의 동작 차이 및 펌웨어 버전 확인의 필요성을 인식하였다.

## 9. Git을 활용한 코드 변경 관리

GitHub를 이용하여 소스 코드, 드라이버 및 시뮬레이션 파일을 관리하였다.

실제 하드웨어에서 수행한 IWDG 실험의 코드 변경 과정을 실험 이후 GitHub에서 재현하고 Diff를 통해 비교하였다.

### 변경 과정

1. 정상 동작 코드 업로드
2. IWDG 강제 리셋 및 리셋 감지 코드 추가
3. Git Diff를 통한 추가 코드 19줄 확인
4. 테스트 코드 삭제 및 정상 동작 코드 복구
5. Git Diff를 통한 삭제 코드 19줄 확인

IWDG 테스트 코드 추가 Commit:

[Add IWDG reset test and reset detection](https://github.com/youjoon03/STM32_Final_Project/commit/75ccf20)

코드 추가 및 삭제 내용을 시각적으로 비교함으로써 변경 사항을 추적하고 관리하는 방법을 학습하였다.

## 10. AI 활용 및 디버깅

프로젝트 수행 과정에서 AI를 활용하여 다음 작업을 보조하였다.

- STM32 HAL 코드 작성 및 수정
- ADC, DMA, PWM 설정 검토
- 타이머 주파수 계산
- 컴파일 오류 원인 분석
- Proteus 시뮬레이션 설정 검토
- AD2 측정 방법 및 결과 분석
- GitHub 변경 이력 관리

AI가 제시한 내용을 그대로 신뢰하지 않고 실제 하드웨어와 시뮬레이션 결과를 비교하여 동작을 검증하였다.

## 11. 프로젝트 파일 구조

    STM32_Final_Project/
    ├── Core/
    │   ├── Inc/
    │   ├── Src/
    │   └── Startup/
    ├── Drivers/
    │   ├── CMSIS/
    │   └── STM32F1xx_HAL_Driver/
    ├── proteus/
    │   ├── STM32_Final_Project_proteus.pdsprj
    │   └── firmware.elf
    ├── ADC_DMA_TimTrigger.ioc
    ├── STM32F103RBTX_FLASH.ld
    ├── platformio.ini
    └── README.md

## 12. 빌드 및 실행 방법

1. GitHub 저장소를 Clone하거나 ZIP 파일로 다운로드한다.
2. Visual Studio Code에서 프로젝트 폴더를 연다.
3. PlatformIO를 이용하여 Build를 실행한다.
4. NUCLEO-F103RB 보드를 연결하고 Upload를 실행한다.
5. Serial Monitor를 115200bps로 설정한다.
6. ADC 입력 전압을 조절하며 PWM 및 UART 출력을 확인한다.

Proteus에서 최신 소스 코드와 동일한 펌웨어를 실행하려면 빌드 후 생성된 firmware.elf 파일을 다시 지정한다.

## 13. 결론

본 프로젝트를 통해 ADC, DMA, TIM, PWM, UART, GPIO 및 IWDG를 하나의 임베디드 시스템으로 통합하는 방법을 학습하였다.

타이머 기반 ADC 샘플링과 DMA를 이용하여 CPU의 데이터 처리 부담을 줄였으며, ADC 입력에 따라 PWM 듀티비가 변화하는 것을 실제 계측기를 통해 확인하였다.

또한 Proteus 시뮬레이션, 실제 하드웨어 검증, AI 기반 디버깅 및 Git 변경 이력 관리를 경험함으로써 임베디드 시스템 설계 및 문제 해결 능력을 향상시켰다.

## 14. 참고자료

- 수업 제공 ADC Timer Trigger DMA 예제
- STM32F103x8/xB Datasheet
- STM32 Reference Manual RM0008
- STM32 Nucleo-64 User Manual UM1724
- STM32 HAL Library
- PlatformIO Documentation
- Digilent WaveForms Documentation
- GitHub Documentation

## 15. 실험 결과 사진

### 15.1 실제 하드웨어 PWM 측정

#### PWM 20kHz 출력

![PWM 20kHz](images/pwm_20khz.png)

#### ADC 입력 전압에 따른 PWM 듀티비 변화

| 0.5V | 1.0V |
|---|---|
| ![0.5V](images/adc_0_5v.png) | ![1.0V](images/adc_1_0v.png) |

| 1.5V | 2.0V |
|---|---|
| ![1.5V](images/adc_1_5v.png) | ![2.0V](images/adc_2_0v.png) |

#### ADC 입력 2.5V

![2.5V](images/adc_2_5v.png)

### 15.2 DMA 완료 콜백 측정

![DMA Callback](images/dma_callback.png)

### 15.3 UART 시리얼 모니터

![UART Monitor](images/uart_monitor.png)

### 15.4 IWDG 강제 리셋 실험

![IWDG Reset](images/iwdg_reset.png)

### 15.5 Proteus 시뮬레이션

#### 전체 회로 구성

![Proteus Circuit](images/proteus_circuit.png)

#### PWM 출력 측정

![Proteus PWM](images/proteus_pwm.png)

| Duty 25% | Duty 75% |
|---|---|
| ![25%](images/proteus_pwm_25percent.png) | ![75%](images/proteus_pwm_75percent.png) |

#### DMA 완료 콜백

![Proteus DMA](images/proteus_dma.png)

#### UART Virtual Terminal

![Proteus UART](images/proteus_uart.png)

### 15.6 Git 변경 이력

#### Commit 기록

![Git Commits](images/git_commits.png)

#### IWDG 테스트 코드 추가 (+19 lines)

![Git Diff Add](images/git_diff_add.png)

#### 정상 동작 코드 복구 (-19 lines)

![Git Diff Delete](images/git_diff_delete.png)
