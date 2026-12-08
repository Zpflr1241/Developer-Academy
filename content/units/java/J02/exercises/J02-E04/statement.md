## 문제
`Averages` 클래스는 점수와 비율을 계산하는 작은 도구다. 일부 호출은 맞는 값을 돌려주지만 일부는 기대값과 다른 값을 돌려준다. 공개 테스트의 실패 메시지에서 기대값과 실제값을 비교해 무엇이 어긋나는지 추론하고, 시작 코드를 고쳐 모든 요구사항을 만족시킨다. 메서드 선언은 주어진 그대로 사용하며(메서드 문법의 정식 설명은 J05), 본문만 고친다.

## 요구사항
1. `average3(a, b, c)`는 세 `int`의 수학적인 산술 평균 (a + b + c) / 3을 `double`로 돌려준다. 소수 부분을 버리지 않는다.
2. `averageOfTwo(a, b)`는 두 `int`의 수학적인 산술 평균 (a + b) / 2를 `double`로 돌려준다. 소수 부분을 버리지 않는다.
3. `ratioPercent(part, whole)`은 `part`가 `whole`의 몇 퍼센트인지 `part / whole * 100`을 `double`로 돌려준다. 소수 부분을 버리지 않는다.
4. 세 메서드 모두 인자가 아래 범위의 어떤 값이어도 결과가 수학적인 값과 같아야 한다. `Integer.MAX_VALUE`나 `Integer.MIN_VALUE` 같은 극단값도 포함한다.
5. `double` 결과는 허용 오차 `1e-6` 이내로 비교한다. 이 범위 안에서 달라 보이는 부동소수점 오차는 요구하지 않는다.

## 구현할 API
```java
public static double average3(int a, int b, int c)
public static double averageOfTwo(int a, int b)
public static double ratioPercent(int part, int whole)
```
- `a`, `b`, `c`는 `Integer.MIN_VALUE` 이상 `Integer.MAX_VALUE` 이하의 임의의 `int`다. 음수도 가능하다.
- `ratioPercent`의 `whole`은 1 이상이고 `part`는 0 이상 `whole` 이하다.
- 예외를 던지지 않는다.

## 예시
| 호출 | 결과 |
|---|---|
| `average3(3, 3, 3)` | `3.0` |
| `average3(1, 2, 4)` | `2.3333333333` (7을 3으로 나눈 값) |
| `averageOfTwo(1, 2)` | `1.5` |
| `averageOfTwo(2000000000, 2000000000)` | `2000000000.0` |
| `ratioPercent(1, 4)` | `25.0` |
| `ratioPercent(2, 3)` | `66.6666666667` |

## 제약 조건
- 편집 대상은 `Averages.java` 하나다. 메서드 이름, 매개변수 타입, 반환 타입은 바꾸지 않는다.
- 반복문과 조건문은 필요 없다. 이미 배운 연산자, 캐스트, 리터럴 표기만으로 고칠 수 있다.
- 수정이 끝나면 `average3`, `averageOfTwo`, `ratioPercent`를 모두 확인한다. 한 메서드의 결함만 고쳐서는 통과할 수 없다.

## 채점 방식
공개 테스트는 대표 값을 확인하며 일부는 시작 코드로 통과하고 일부는 실패한다. 실패 메시지의 기대값과 실제값을 비교해 원인을 추론한다. 평가 테스트는 `int` 범위의 극단값(`Integer.MAX_VALUE`, `Integer.MIN_VALUE`), 음수 평균, 0, 합이 `int` 범위를 넘는 경우, 비율이 정수가 아닌 경우를 확인한다. 모든 `double` 비교는 허용 오차 `1e-6`을 쓴다.
