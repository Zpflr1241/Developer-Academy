## 문제
서버 가동 시간이나 영상 길이는 흔히 "총 몇 초"로 기록된다. 사람이 읽으려면 일·시·분·초로 나누어야 한다. 총 초를 정수 나눗셈과 나머지 연산으로 분해하는 메서드 4개와, 반대로 일·시·분·초를 총 초로 합치는 메서드 1개를 구현한다. 총 초는 30억처럼 `int` 범위(약 21억)를 넘을 수 있으므로 자료형과 계산 순서를 신경 써야 한다. 한 메서드가 여러 값을 돌려줄 수 없으므로(배열은 J04에서 배운다) 성분마다 메서드를 따로 둔다.

## 요구사항
1. `days(totalSeconds)`는 총 초에 들어 있는 **완전한 하루(86,400초)의 수**를 돌려준다.
2. `hours(totalSeconds)`는 하루를 모두 뺀 나머지에서 **완전한 시간(3,600초)의 수**를 돌려준다. 결과는 0 이상 23 이하다.
3. `minutes(totalSeconds)`는 시간을 모두 뺀 나머지에서 **완전한 분(60초)의 수**를 돌려준다. 결과는 0 이상 59 이하다.
4. `seconds(totalSeconds)`는 분을 모두 뺀 **남은 초**를 돌려준다. 결과는 0 이상 59 이하다.
5. `toTotalSeconds(days, hours, minutes, seconds)`는 위 분해의 역변환으로, 각 성분을 초로 환산해 합한 총 초를 `long`으로 돌려준다.
6. 입력이 `int` 범위를 넘어도 정확해야 한다. 총 초가 3,000,000,000이거나 `toTotalSeconds`의 결과가 `int` 범위를 넘는 경우도 올바른 값을 돌려준다.
7. 총 초가 유효한 입력일 때 `toTotalSeconds(days(t), hours(t), minutes(t), seconds(t))`는 항상 `t`와 같다.

## 구현할 API
```java
public static int days(long totalSeconds)
public static int hours(long totalSeconds)
public static int minutes(long totalSeconds)
public static int seconds(long totalSeconds)
public static long toTotalSeconds(int days, int hours, int minutes, int seconds)
```
- 클래스와 메서드 선언은 주어진 그대로 사용한다. 메서드 문법의 정식 설명은 J05이며, 이 문제에서는 각 메서드의 본문만 작성한다. 매개변수는 본문 안에서 변수처럼 읽는다.
- `totalSeconds`는 0 이상 1,000,000,000,000(10^12) 이하다. 음수는 입력으로 주어지지 않으며 처리 방식을 정하지 않는다.
- `toTotalSeconds`의 인자는 `days`가 0 이상 11,574,074 이하(총 초 10^12의 일 수), `hours`가 0 이상 23 이하, `minutes`와 `seconds`가 각각 0 이상 59 이하다.
- 반환 타입이 `int`인 메서드의 결과는 위 범위에서 항상 `int`에 들어간다. 큰 값에서 작은 타입으로 바꿀 때는 캐스트 `(int)`를 쓴다(J02-L03).
- 예외를 던지지 않는다.

## 예시
| 호출 | 결과 |
|---|---|
| `days(90061)`, `hours(90061)`, `minutes(90061)`, `seconds(90061)` | `1`, `1`, `1`, `1` (1일 1시간 1분 1초) |
| `days(3661)`, `hours(3661)`, `minutes(3661)`, `seconds(3661)` | `0`, `1`, `1`, `1` |
| `days(86399)`, `hours(86399)` | `0`, `23` |
| `toTotalSeconds(1, 1, 1, 1)` | `90061` |
| `toTotalSeconds(0, 0, 0, 0)` | `0` |

## 제약 조건
- 반복문과 조건문 없이 산술 연산자(`/`, `%`, `*`, `+`)와 캐스트만으로 풀 수 있다.
- 숫자 `86400`, `3600`, `60`을 코드에 직접 써도 된다. 읽기 쉽게 `final` 상수로 이름을 붙여도 된다(J02-L02).
- 편집 대상은 `TimeParts.java` 하나다.

## 채점 방식
공개 테스트는 대표 분해(1일 1시간 1분 1초, 0, 1시간 미만)와 역변환을 확인한다. 평가 테스트는 59와 60, 3,599와 3,600, 86,399와 86,400 같은 단위 경계, `int` 범위를 넘는 총 초(3,000,000,000)와 최대 입력(10^12), `int` 범위를 넘는 `toTotalSeconds` 결과, 분해와 합치기의 왕복 일치를 확인한다.
