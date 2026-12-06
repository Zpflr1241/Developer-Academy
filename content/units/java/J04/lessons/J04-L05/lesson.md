---
id: J04-L05
unit: J04
title: StringBuilder와 문자열 처리 비용
order: 5
summary: 반복 문자열 연결이 중간 객체와 복사를 만들어 O(n^2)이 되는 과정을 분석하고, StringBuilder의 가변 버퍼와 용량 증가로 이를 개선하는 방법, 그리고 split, join, format 사용 패턴을 정리한다.
objectives:
  - 반복문 안의 문자열 += 연결이 만드는 중간 객체 수와 복사량을 계산하고 O(n^2)임을 설명한다
  - 단일 식의 + 연결과 반복문 안의 연결이 컴파일러에서 다르게 취급되는 이유를 구분한다
  - StringBuilder의 버퍼, 길이, 용량의 관계와 용량 증가가 총 비용을 선형으로 만드는 이유를 설명한다
  - append, insert, reverse, setLength, toString을 사용해 문자열을 조립하고 편집한다
  - split의 정규식 인자와 끝의 빈 문자열 제거 동작, String.join, String.format을 올바르게 사용한다
prerequisites: [J04-L04]
estimated_minutes: 55
related_exercises: [J04-E05, J04-E07]
examples: [J04-L05-X01, J04-L05-X02, J04-L05-X03, J04-L05-X04]
references:
  - {title: "Java SE 17 API: java.lang.StringBuilder", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/StringBuilder.html"}
  - {title: "Java SE 17 API: java.lang.String", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html"}
  - {title: "Java SE 17 API: java.util.Formatter", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Formatter.html"}
  - {title: "The Java Language Specification SE 17, 15.18.1 String Concatenation Operator +", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.18.1"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- 반복문 안에서 `s += x`를 $n$번 실행할 때 만들어지는 객체 수와 복사되는 문자 수를 식으로 세고, 왜 $O(n^2)$인지 설명한다.
- 같은 작업을 `StringBuilder`로 바꾸었을 때 비용이 $O(n)$이 되는 이유를 버퍼와 용량 증가로 설명한다.
- `append`, `insert`, `reverse`, `setLength`, `toString`의 동작과 `StringBuilder`가 `String`이 아니라는 점을 코드에서 올바르게 다룬다.
- `split`, `String.join`, `String.format`의 규칙(정규식 인자, 끝의 빈 문자열, 서식 지정자)을 예측하고 사용한다.

## 선수 지식

- `String`이 불변이고 메서드가 새 객체를 반환한다는 사실: [String의 불변성과 동등성](lesson:J04-L04)
- 시간복잡도의 기본 표기 $O(n)$, $O(n^2)$과 등차수열의 합 $\sum_{i=1}^{n} i$.
- 반복문과 `char` 순회(J03 단원, [배열의 선언, 생성, 순회](lesson:J04-L01)).

## 개념과 배경

### 불변성의 대가

`String`이 불변이므로 문자열의 끝에 글자 하나를 붙이는 연산은 기존 객체를 늘릴 수 없고, 길이 $L+1$짜리 새 객체를 만들어 기존 $L$글자와 새 글자를 복사해야 한다. 한 번은 사소하지만 반복하면 이야기가 달라진다. 로그 한 줄씩 이어 붙여 보고서를 만들거나, 문자 하나씩 처리한 결과를 모아 문자열로 반환하는 알고리즘 문제의 흔한 패턴이 모두 이 구조다.

해법은 **내용을 바꿀 수 있는 별도 객체**를 두는 것이다. `StringBuilder`는 문자들이 담긴 가변 버퍼를 가진 객체로, 이어 붙이는 동안에는 새 객체를 만들지 않고 버퍼 안에 쓴다. 다 만든 뒤 `toString()`으로 한 번만 불변 `String`으로 바꾼다. "작업 중에는 가변, 완성 후에는 불변"이 이 클래스의 존재 이유다.

### 비교 대상

| 도구 | 가변성 | 스레드 안전 | 용도 |
|---|---|---|---|
| `String` | 불변 | 안전(읽기 전용) | 값으로 전달·저장·비교 |
| `StringBuilder` | 가변 | 아님 | 단일 스레드에서의 조립과 편집 |
| `StringBuffer` | 가변 | 메서드가 동기화됨 | 오래된 코드. 새 코드는 보통 `StringBuilder`를 쓴다 |

동기화 비용 때문에 대부분의 경우 `StringBuilder`가 기본 선택이다. 스레드는 J15 단원에서 다룬다.

## 문법과 사용법

### StringBuilder의 기본 메서드

```java
StringBuilder sb = new StringBuilder();      // 빈 버퍼
sb.append("abc").append(1).append('x');      // 체이닝. 값을 문자열로 바꿔 끝에 붙인다.
sb.insert(0, ">> ");                         // 위치 0에 삽입: 뒤쪽 내용이 밀린다.
sb.reverse();                                // 제자리에서 뒤집는다.
sb.setLength(3);                             // 길이를 3으로 자른다(늘리면 '\0'으로 채운다).
sb.deleteCharAt(sb.length() - 1);            // 마지막 문자 삭제
String result = sb.toString();               // 현재 내용을 새 String으로 복사해 반환
int n = sb.length();                         // 현재 담긴 문자 수(용량이 아니다)
```

`append`와 `insert`, `reverse`, `setLength`는 모두 같은 `StringBuilder` 객체를 수정한다. `append`, `insert`, `reverse`는 `this`를 반환하므로 메서드 체이닝이 가능하다. 이 점이 `String`의 메서드와 반대다. `String`은 새 객체를 반환하고, `StringBuilder`는 자기 자신을 바꾼다.

`StringBuilder`는 `String`이 아니다. `String s = sb;`는 컴파일되지 않는다(오류 예제). 문자열이 필요하면 `toString()`을 호출해야 한다. `System.out.println(sb)`가 동작하는 것은 `println`이 `String.valueOf(sb)`를 거쳐 `toString()`을 호출하기 때문이다.

내용 비교 주의: `StringBuilder`는 `equals`를 재정의하지 않아 **같은 객체인지**만 비교한다. 내용을 비교하려면 `sb.toString().equals(...)` 또는 `sb.compareTo(other)`(Java 11 이후)를 쓴다.

### 용량(capacity)과 길이(length)

`length()`는 담긴 문자 수이고 `capacity()`는 새 버퍼를 만들지 않고 담을 수 있는 최대 문자 수다. 용량은 길이 이상이다. 용량을 넘겨 쓰려 하면 더 큰 버퍼를 만들고 내용을 옮긴다. 용량을 미리 알면 `new StringBuilder(10_000)`처럼 초기 용량을 줄 수 있다.

### split, join, format

```java
String[] parts = "a,b,,c,,".split(",");      // 정규식으로 분리. 끝의 빈 문자열은 제거된다.
String all = String.join("-", "x", "y", "z");   // "x-y-z"
String line = String.format("%-6s|%5d|%.2f", "id", 42, 3.14159);
```

`split(regex)`의 인자는 **문자열 리터럴이 아니라 정규식(regular expression)**이다. 정규식 자체는 이 과정에서 깊이 다루지 않으며(문자열 처리 과제에서 필요한 최소만 쓴다), 여기서는 주어진 형태를 그대로 사용한다. `.`, `|`, `*`, `+`, `?`, `(`, `)`, `[`, `{`, `\`, `^`, `$`은 정규식에서 특수 의미이므로 문자 그대로 쓰려면 `\\.`처럼 이스케이프한다(자바 문자열에서 `\`를 쓰려면 `\\`).

`split`의 반환 규칙(String Javadoc이 정의):

- 한 인자짜리 `split(regex)`는 `split(regex, 0)`과 같다. limit이 0이면 **배열 끝의 빈 문자열을 모두 제거**한다.
- limit이 음수이면 길이 제한 없이 끝의 빈 문자열도 유지한다.
- 입력에 구분자가 없으면 입력 전체를 담은 원소 1개짜리 배열이다. 빈 문자열 `""`도 마찬가지로 `[""]`(길이 1)다.
- 구분자가 연속하면 사이에 빈 문자열 원소가 생긴다(`"a,,b"` → `a`, 빈 문자열, `b`).

`String.join(delim, ...)`은 구분자를 원소 사이에만 넣는다. 첫 원소 앞이나 마지막 원소 뒤에 구분자가 붙지 않으므로 "마지막 쉼표 제거" 코드를 쓸 필요가 없다. 두 번째 인자로 `Iterable<? extends CharSequence>`(예: `List<String>`)도 받는다. 컬렉션은 J10 단원에서 정식으로 다루므로 여기서는 `Arrays.asList`로 배열을 감싼 주어진 형태를 사용한다.

`String.format(fmt, args...)`는 서식 지정자로 문자열을 만든다. 자주 쓰는 지정자는 다음과 같다.

| 지정자 | 의미 | 예 |
|---|---|---|
| `%d` | 정수 | `%5d`는 폭 5로 오른쪽 정렬, `%05d`는 0으로 채움 |
| `%s` | 문자열(아무 객체나 `toString`) | `%-5s`는 왼쪽 정렬 |
| `%.2f` | 소수점 아래 2자리 부동소수점 | 반올림(HALF_UP) |
| `%n` | 플랫폼 줄바꿈 | |
| `%%` | 글자 `%` 자체 | |

`%.2f`의 소수점 모양은 기본 로캘에 따라 달라질 수 있다(어떤 로캘은 소수점으로 쉼표를 쓴다). 결과가 항상 같아야 하는 프로그램은 `String.format(Locale.US, ...)`처럼 로캘을 지정한다.

## 동작 원리

### += 연결이 만드는 중간 객체

다음 코드를 보자.

```java
String s = "";
for (int i = 0; i < n; i++) {
    s = s + "x";
}
```

각 반복마다 `s + "x"`는 새 `String`을 만든다. 반복 $i$번째(1부터)에서 만들어지는 새 객체의 길이는 $i$이고, 그 객체를 채우기 위해 기존 $i-1$글자와 새 글자 1개, 즉 $i$글자를 쓴다. 따라서 총 복사량은

$$
T(n) = \sum_{i=1}^{n} i = \frac{n(n+1)}{2} = O(n^2)
$$

이다. $n$이 10배가 되면 복사량은 약 100배가 된다. 중간 객체는 $n$개 만들어지고 직전 것을 제외한 모두가 즉시 쓰레기가 된다. GC가 처리하지만 복사 자체는 사라지지 않는다. 이것은 JVM이 얼마나 영리한가의 문제가 아니라 **불변 객체에서 끝에 붙이기를 새 객체로만 표현할 수 있다**는 모델에서 나오는 비용이다.

### 단일 식의 + 와 반복문 안의 +

"`+` 연결은 느리니 항상 피하라"는 과장이다. 구분해야 할 것은 연결이 **몇 번 실행되는가**다.

- `"[" + a + ", " + b + "]"`처럼 하나의 식에서 여러 `+`로 이어진 연결은 컴파일러가 하나의 연결 연산으로 처리한다. Java 9 이후 javac는 이를 `invokedynamic`(`StringConcatFactory`) 호출로 컴파일하고, 그 이전 컴파일러는 임시 `StringBuilder`로 번역했다. 어느 쪽이든 이 식 하나에서 중간 `String`을 여러 개 만들지 않는다. 이 컴파일 방식은 구현 세부사항이고, 명세([JLS 15.18.1](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.18.1))가 보장하는 것은 결과 문자열의 내용이다.
- 그러나 **반복문 본문 안의 연결**은 반복 한 번마다 새 연결 연산을 실행한다. 한 번의 연결이 효율적이어도 매 반복에서 지금까지 쌓인 전체 문자열을 다시 복사하므로 위의 $O(n^2)$가 된다. 컴파일러는 반복 사이에 걸쳐 `StringBuilder`를 재사용해 주지 않는다.

그러므로 규칙은 이렇다. 몇 번 안 되는 고정된 연결은 `+`로 읽기 좋게 쓰고, 반복 횟수에 비례해 문자열이 자라는 곳은 `StringBuilder`를 쓴다.

### StringBuilder의 버퍼와 용량 증가

`StringBuilder`는 내부에 문자 버퍼(배열)와 현재 길이를 가진다. `append`는 길이 뒤의 빈 칸에 문자를 쓰고 길이를 늘린다. 버퍼가 가득 차면 더 큰 새 배열을 할당하고 기존 내용을 복사한 뒤 버퍼 참조를 교체한다. 아래 그림의 용량 수치(16, 34, 70)는 이 강의 실행 환경(HotSpot, JDK 17)에서 관찰한 값이며 명세가 정한 값이 아니다.

```mermaid
flowchart LR
  A["빈 StringBuilder: 길이 0, 용량 16"] -->|"16번 append: 복사 없음"| B["길이 16, 용량 16 (가득 참)"]
  B -->|"17번째 append: 용량 부족"| C["새 배열 할당, 기존 16글자 복사"]
  C --> D["길이 17, 용량 34"]
  D -->|"34번째까지 복사 없음, 35번째에서 다시 증가"| E["길이 35, 용량 70"]
  E --> F["용량이 점점 커질수록 증가 횟수는 드물어진다"]
```

용량을 늘릴 때 **일정한 배수로** 늘리는 것이 핵심이다. 용량이 $c$에서 약 $2c$로 늘어나는 정책이라면 $n$글자를 붙이는 동안의 총 복사량은 대략 $c_0 + 2c_0 + 4c_0 + \dots$로 마지막 용량의 2배 이하다. 즉 $n$글자에 대해 $O(n)$ 복사이며, 글자 하나당 평균(분할 상환) 상수 비용이다. 증가량이 고정 상수(예: 매번 +16)라면 총 복사량은 다시 $O(n^2)$이 된다. 이 구분이 "버퍼 증가 정책"의 의미다.

구체적인 증가 수치는 **구현 세부사항**이다. [StringBuilder Javadoc](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/StringBuilder.html)은 내부 버퍼가 넘치면 용량이 자동으로 늘어난다고만 약속한다. 이 강의의 실행 환경(HotSpot, JDK 17)에서 기본 생성자의 초기 용량은 16이고 증가 시 `(이전 용량 * 2) + 2` 이상으로 늘리는 구현이 관찰된다(16, 34, 70, 142, ...). 이 숫자를 코드가 가정하거나 시험 정답으로 암기할 필요는 없다. 외워야 하는 것은 "증가는 배수 단위라서 평균 비용이 일정하다"는 구조다.

`toString()`은 현재 길이만큼의 내용을 새 `String`으로 복사한다. 비용은 $O(\text{길이})$이므로 **반복문 안에서 매번 호출하면** 같은 $O(n^2)$ 문제를 다시 만든다. 완성한 뒤 한 번만 호출한다.

## 실행 예제

### +=와 StringBuilder의 복사량 비교

{{example:J04-L05-X01}}

시간 측정은 실행마다 달라지므로 쓰지 않고, 연산 횟수를 결정적으로 센다. `+=` 쪽은 매 반복에서 `s != before`로 참조가 바뀐 횟수를 세어 객체 수 `2000`을 얻었고, 기존 길이에 새 글자 1을 더한 값을 누적해 복사된 문자 수 `2001000`을 얻었다. 이 값은 식 $\frac{n(n+1)}{2}$에 $n = 2000$을 넣은 $\frac{2000 \times 2001}{2} = 2001000$과 마지막 줄에서 일치한다. 계산이 코드가 아니라 모델에서 나온다는 증거다.

`StringBuilder`는 같은 `sb` 객체에 2000번 `append`하고 최종 길이 2000, 결과 내용이 `+=` 결과와 같음(`true`)을 확인한다. 복사량은 용량 증가 때의 복사뿐이어서 대략 $n$의 상수배다. 두 방식의 결과 문자열은 같고, 차이는 과정의 비용에만 있다. $n$을 2000에서 20000으로 늘리면 `+=`의 복사량은 약 2억이 되고 `StringBuilder`는 약 10배만 늘어난다.

### 용량 증가와 편집 메서드

{{example:J04-L05-X02}}

첫 부분의 출력은 HotSpot JDK 17 기준의 관찰이다. 길이 17에서 용량이 34로, 35에서 70으로, 71에서 142로 바뀐다. 용량이 바뀌는 순간만 출력했기 때문에 100번의 `append` 중 증가는 3번뿐이다. 이 숫자는 구현 세부사항이어서 다른 JDK에서는 달라질 수 있고 그래도 프로그램의 의미는 변하지 않는다.

후반부는 편집 메서드의 동작이다. `insert(0, "hello ")`는 기존 `world`를 뒤로 밀고 앞에 넣어 `hello world`가 되고 `append('!')`가 `hello world!`를 만든다. `reverse()`는 제자리에서 뒤집고 자기 자신을 반환하므로 `println(t.reverse())`의 결과 `!dlrow olleh`는 곧 `t`가 뒤집힌 상태다. 그래서 다음 줄은 `t.reverse()`로 다시 뒤집어 원래 방향으로 돌린 뒤 `setLength(5)`로 앞 5글자만 남긴다(`hello|5`). 이렇게 이전 호출의 부수 효과가 다음 호출에 이어지는 것이 `StringBuilder`를 읽는 가장 큰 주의점이다. `setLength(7)`로 늘리면 새로 생긴 칸은 문자 코드 0(`'\0'`)이어서 `charAt(6)`의 정수값이 `0`이고 길이는 `7`이다.

### split, join, format

{{example:J04-L05-X03}}

첫 두 줄이 가장 중요하다. `"a,b,,c,,"`를 `split(",")`하면 가운데 빈 문자열(`b`와 `c` 사이)은 유지되지만 끝에 있던 두 개의 빈 문자열은 제거되어 길이 `4`다. limit을 `-1`로 주면 끝의 빈 문자열도 남아 길이 `6`이다. 세 번째 줄 `"".split(",").length`는 구분자가 없는 입력이므로 입력 전체를 담은 원소 1개(빈 문자열)가 되어 `1`이다.

네 번째 줄 `"a.b.c".split(".")`은 정규식의 `.`이 모든 문자에 일치하기 때문에 모든 위치가 구분자가 되고, 남은 것이 모두 끝의 빈 문자열이어서 모두 제거되어 길이 `0`이다. 의도대로 점으로 나누려면 `"\\."`를 쓴다(다섯 번째 줄 `[a, b, c]`). 여섯 번째 줄은 `[0-9]+` 정규식이 연속한 숫자열을 하나의 구분자로 취급해 `a`, `b`, `c`를 얻는 예다.

`String.join`은 구분자를 사이에만 넣는다. 배열 `a`(= `a`, `b`, 빈 문자열, `c`)를 `/`로 이으면 `a/b//c`다. 빈 원소도 자리를 차지하므로 `//`가 생긴다. 마지막 두 줄의 서식에서 `%5d`는 폭 5의 오른쪽 정렬(`   42`), `%-5s`는 왼쪽 정렬(`ab   `), `%05d`는 앞을 0으로 채운 `00042`, `%.2f`는 `3.14`가 되었다. `%%`는 글자 `%`다.

## 오류 예제

{{example:J04-L05-X04}}

`String text = sb;`는 컴파일 오류다. javac(영어 로캘)는 다음과 같이 보고한다.

```
Main.java:4: error: incompatible types: StringBuilder cannot be converted to String
        String text = sb;                 // StringBuilder는 String이 아니다
                      ^
1 error
```

메시지를 읽는 순서는 "무슨 타입을 어디에 대입하려 했는가"다. 오른쪽이 `StringBuilder`이고 왼쪽이 `String`이라 변환 불가라는 뜻이며, 둘은 상속 관계가 없는 별개의 클래스다. 고치는 법은 `String text = sb.toString();`이다. 암묵적 변환이 없다는 점이 `println(sb)`처럼 `Object`를 받는 메서드에 넘기는 것과 대비된다. 한편 `sb.equals("abc")`는 컴파일은 되지만 항상 `false`다. `equals`는 `Object`를 받으므로 타입 오류가 나지 않고 논리 오류로만 드러난다. 이런 종류가 컴파일 오류보다 찾기 어렵다.

## 흔한 오해와 실패 원인

**오해 1. "`+`는 느리니까 문자열 연결에 `+`를 쓰면 안 된다."** 고정된 몇 번의 연결은 `+`가 읽기 좋고 컴파일러가 효율적으로 처리한다. 문제는 반복 횟수에 비례해 자라는 문자열을 반복문 안에서 `+=`로 만드는 것이다. 기준은 "연결 연산이 몇 번 실행되고 그때 문자열이 얼마나 긴가"다.

**오해 2. "`StringBuilder`를 쓰면 객체가 하나라서 복사가 없다."** 버퍼가 넘치면 새 배열로 복사한다. 용량을 배수로 키우기 때문에 총 복사량이 선형일 뿐이다. 최종 크기를 알면 초기 용량을 지정해 증가 자체를 피할 수 있다.

**오해 3. "`sb.reverse()`는 뒤집은 새 `StringBuilder`를 반환한다."** 같은 객체를 뒤집어 그대로 반환한다. 원본을 보존해야 하면 `new StringBuilder(original).reverse()`처럼 복사본에 쓴다.

**오해 4. "`length()`가 용량이다."** `length()`는 담긴 문자 수이고, 용량은 버퍼의 크기다. `capacity()`가 길이보다 큰 것은 정상이다.

**오해 5. "`split`의 인자는 일반 문자열이다."** 정규식이다. `"a|b".split("|")`는 `|`가 정규식에서 "또는"이라 빈 패턴과 같아 글자 단위로 쪼개진다. 점, 파이프, 괄호, 대괄호, 별표, 더하기 기호는 `\\`로 이스케이프한다.

**오해 6. "`split` 결과의 길이는 구분자 수 + 1이다."** limit이 0이면 끝의 빈 문자열이 제거되어 더 짧아질 수 있고, `",,,".split(",")`처럼 조각이 모두 비면 길이 0이다(반대로 구분자가 한 번도 일치하지 않는 빈 입력 `""`은 `[""]`로 길이 1이다). 필드 수가 고정된 CSV 같은 입력에서 끝 필드가 비어 있는 행을 처리할 때는 `split(",", -1)`을 쓴다. 이 경계는 [경계값 사고](lesson:J04-L06)에서 입력 목록에 넣어야 하는 대표 사례다.

**오해 7. "`toString()`은 공짜다."** 매번 현재 내용을 복사한다. 반복문 안에서 `sb.toString()`으로 중간 결과를 확인하거나 비교하면 `+=`와 같은 $O(n^2)$ 문제가 돌아온다.

## 실무 적용과 한계

- 로그 한 줄이나 SQL 구문처럼 길이가 정해진 몇 번의 연결은 `+`나 `String.format`으로 쓰고, 파일의 모든 줄이나 컬렉션의 모든 원소를 이어 붙이는 코드는 `StringBuilder` 또는 `String.join`을 쓴다.
- 구분자 사이 삽입이 필요한 경우 `String.join`이 가장 간결하다. `StringBuilder`로 직접 쓴다면 "첫 원소 여부로 구분자 처리" 패턴이나 마지막에 `setLength(sb.length() - delimiterLength)`로 끝의 구분자를 지우는 패턴이 자주 쓰인다. 두 번째 패턴은 비어 있는 입력에서 길이가 음수가 되지 않도록 주의가 필요하다(경계 입력).
- `String.format`은 편하지만 호출마다 서식 문자열을 해석하므로 매우 큰 루프의 최내부에서는 비싸다. 가독성이 이득이면 쓰고, 병목이 측정될 때 바꾼다. 측정 없이 미리 최적화하지 않는다.
- 이 강의에서 센 복사량은 이론적 모델이다. 실제 실행 시간은 JIT 컴파일, GC, CPU 캐시에 영향을 받는다. 성능 주장은 모델 분석으로 방향을 잡고 측정(J17 단원)으로 확인한다.
- `split`은 호출마다 정규식을 해석하는 비용이 든다. OpenJDK는 구분자가 정규식 특수 문자가 아닌 한 글자일 때 정규식 컴파일을 건너뛰는 빠른 경로를 두고 있지만, 이 역시 구현 세부사항이다. 큰 입력을 파싱하는 알고리즘 문제에서는 `StringTokenizer`나 직접 순회가 쓰이기도 한다. 이 선택은 입력 크기와 제한에 근거한다.

## 자기 설명 확인 문제

**Q1.** 길이 $n$의 문자열을 `s += c`로 한 글자씩 만들면 왜 $O(n^2)$이고, `StringBuilder`는 왜 $O(n)$인가?

<details><summary>모범 설명 보기</summary>

`String`은 불변이어서 끝에 글자를 붙일 때마다 새 객체를 만들고 기존 내용을 모두 복사한다. $i$번째 반복의 복사량이 $i$글자이므로 총합은 $\frac{n(n+1)}{2}$이고 이는 $O(n^2)$이다. `StringBuilder`는 같은 가변 버퍼에 쓰고, 버퍼가 가득 찰 때만 용량을 배수로 늘려 복사한다. 배수 증가의 총 복사량은 최종 크기의 상수배이므로 전체가 $O(n)$이다.

</details>

**Q2.** `"a" + b + "c" + d` 같은 한 줄의 연결과 반복문 안의 `s += x`는 둘 다 `+`인데 왜 비용 구조가 다른가?

<details><summary>모범 설명 보기</summary>

한 줄의 연결은 컴파일러가 하나의 연결 연산으로 묶어 처리하므로 모든 조각을 한 번에 이어 붙인 결과 객체 하나만 만든다. 반복문 안의 `s += x`는 반복마다 새로운 연결 연산이 실행되고, 매번 지금까지 쌓인 `s` 전체를 복사한다. 연결 한 번의 효율이 아니라 연결이 실행되는 횟수와 그때의 길이가 비용을 결정한다.

</details>

**Q3.** `StringBuilder`의 용량이 16, 34, 70처럼 늘어나는 숫자를 외울 필요가 없는 이유와, 반드시 알아야 하는 성질은 무엇인가?

<details><summary>모범 설명 보기</summary>

구체적인 증가 수치는 JDK 구현의 세부사항이고 명세가 보장하지 않아 바뀔 수 있다. 알아야 할 성질은 용량이 일정 배수로 증가한다는 점이다. 이 덕분에 증가(복사)가 드물게 일어나 글자당 평균 비용이 상수이고, 증가량을 고정 상수로 하면 다시 $O(n^2)$이 된다는 비교까지 이해해야 한다.

</details>

**Q4.** `"a.b.c".split(".")`의 길이가 3이 아니라 0인 이유를 설명하고, 의도대로 만들려면 어떻게 고쳐야 하는가?

<details><summary>모범 설명 보기</summary>

`split`의 인자는 정규식이고 정규식에서 `.`은 모든 문자와 일치한다. 따라서 문자열의 모든 글자가 구분자가 되어 남는 조각이 모두 빈 문자열이고, limit이 0이면 끝의 빈 문자열이 제거되므로 모두 사라져 길이 0이다. 점 문자 자체로 나누려면 `split("\\.")`처럼 이스케이프한다.

</details>

## 관련 실습

- [J04-E05 런 길이 압축기 구현](exercise:J04-E05): 표준 입력 문자열을 `StringBuilder`로 압축한다. 빈 문자열, 길이 1, 모두 같은 문자라는 경계 입력을 처리해야 한다. 먼저 이 강의의 `append`와 `setLength`를 익힌 뒤 풀면 좋다.
- [J04-E07 문자열 연결 코드 리팩터링](exercise:J04-E07): 동작하는 코드를 동작을 보존하며 `StringBuilder` 기반으로 개선한다. 이 강의의 $O(n^2)$ 분석이 리팩터링의 근거가 된다.

풀이 순서는 J04-E05, J04-E07을 권장한다. 정확성을 지키며 바꾸는 방법은 [경계값 사고와 단위 테스트 읽고 쓰기](lesson:J04-L06)에서 이어진다.

## 참고 자료

- [Java SE 17 API: StringBuilder](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/StringBuilder.html): 메서드 목록과 `reverse`, `setLength`의 계약
- [Java SE 17 API: String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html): `split`, `join`, `format`의 계약
- [Java SE 17 API: Formatter](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/util/Formatter.html): 서식 지정자 전체 목록
- [JLS SE 17, 15.18.1 String Concatenation Operator +](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.18.1)
