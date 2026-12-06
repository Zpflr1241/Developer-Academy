## 문제
한 반 학생들의 성적이 `int[]`로 주어진다. 담당 교사는 최고 점수, 평균, 기준 점수 이상을 받은 학생 수를 자주 확인한다. `ScoreStats` 클래스의 정적 메서드 3개를 구현한다. 메서드 선언과 시그니처는 시작 코드에 제공되어 있으므로 본문만 채우면 된다(메서드 선언 문법은 J05에서 자세히 배운다).

## 요구사항
1. `max(scores)`는 scores의 가장 큰 값을 반환한다. 빈 배열이면 `-1`을 반환한다.
2. `average(scores)`는 모든 원소의 합을 원소 수로 나눈 평균을 `double`로 반환한다. 소수 부분을 버리지 않는다. 빈 배열이면 `0.0`을 반환한다.
3. `countAtLeast(scores, threshold)`는 `threshold` 이상인 원소의 개수를 반환한다. 값이 `threshold`와 같은 원소도 센다. 빈 배열이면 `0`을 반환한다.
4. 세 메서드 모두 입력 배열의 내용과 순서를 바꾸지 않는다.

## 구현할 API
```java
public static int max(int[] scores)
public static double average(int[] scores)
public static int countAtLeast(int[] scores, int threshold)
```
- 인자 `scores`는 `null`이 아니다. 길이는 0 이상이다.
- `threshold`는 임의의 정수다.
- 예외를 던지지 않는다. 빈 배열은 위 규칙에 따른 값을 반환한다.

## 예시
| 호출 | 결과 |
|---|---|
| `max(new int[]{70, 95, 80})` | `95` |
| `max(new int[]{})` | `-1` |
| `average(new int[]{80, 91})` | `85.5` |
| `average(new int[]{0, 1})` | `0.5` |
| `average(new int[]{})` | `0.0` |
| `countAtLeast(new int[]{59, 60, 61}, 60)` | `2` |
| `countAtLeast(new int[]{}, 60)` | `0` |

## 제약 조건
- 성적은 0 이상 100 이하의 정수다. 배열 길이는 1000 이하다.
- `java.util.Arrays` 같은 라이브러리 없이 반복문으로 구현할 수 있다.

## 채점 방식
공개 테스트는 대표 입력과 빈 배열의 결과를 확인한다. 평가 테스트는 최댓값의 위치, 길이 1, 중복 값, 정수 나눗셈 여부, 기준값 경계, 입력 배열 불변을 확인한다. `double` 결과는 `1e-9` 오차 이내로 비교한다.
