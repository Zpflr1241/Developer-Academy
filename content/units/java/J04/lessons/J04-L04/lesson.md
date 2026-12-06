---
id: J04-L04
unit: J04
title: String의 불변성과 동등성
order: 4
summary: String 객체가 바뀌지 않는다는 말의 정확한 의미, 문자열 리터럴과 문자열 풀이 만드는 ==의 결과, equals와 compareTo의 계약, char가 UTF-16 코드 유닛이라는 사실이 length()에 미치는 영향을 설명한다.
objectives:
  - String 메서드가 원본을 바꾸지 않고 새 객체를 반환한다는 사실로 코드 실행 후 변수의 상태를 예측한다
  - 문자열 리터럴, 컴파일 타임 상수식, 실행 시점 연결, new String의 ==와 equals 결과를 구분해 예측한다
  - 명세가 보장하는 문자열 동작과 JVM 구현 세부사항을 구분해 설명한다
  - equals, equalsIgnoreCase, compareTo의 반환 규칙을 사용해 문자열을 올바르게 비교한다
  - char와 UTF-16 코드 유닛의 관계로 length()가 문자 수와 다를 수 있는 이유를 설명한다
prerequisites: [J04-L02]
estimated_minutes: 50
related_exercises: [J04-E04]
examples: [J04-L04-X01, J04-L04-X02, J04-L04-X03, J04-L04-X04, J04-L04-X05]
references:
  - {title: "The Java Language Specification SE 17, 3.10.5 String Literals", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-3.html#jls-3.10.5"}
  - {title: "The Java Language Specification SE 17, 15.21.3 Reference Equality Operators == and !=", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.21.3"}
  - {title: "The Java Language Specification SE 17, 15.29 Constant Expressions", url: "https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.29"}
  - {title: "Java SE 17 API: java.lang.String", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html"}
  - {title: "Java SE 17 API: java.lang.Character", url: "https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Character.html"}
version: 1.0.0
status: published
---

## 학습 목표

이 강의를 마치면 다음을 할 수 있다.

- `s.toUpperCase();`처럼 반환값을 버리는 호출이 왜 아무 일도 하지 않는지 설명하고, 호출 뒤 각 변수가 가리키는 문자열을 예측한다.
- `==`가 `true`인 문자열 쌍과 `false`인 문자열 쌍을 코드만 보고 구분하고, 그 근거를 "언어 명세가 보장하는 것"과 "JVM이 구현한 방식"으로 나누어 말한다.
- 문자열 내용을 비교할 때 `equals`, `equalsIgnoreCase`, `compareTo` 중 목적에 맞는 것을 고른다.
- `length()`가 눈에 보이는 글자 수가 아니라 UTF-16 코드 유닛 수임을 보충 문자 예제로 확인한다.

## 선수 지식

- 참조 변수가 스택에, 객체가 힙에 놓이고 대입이 참조 값을 복사한다는 모델: [참조와 메모리 구조: 별칭과 복사](lesson:J04-L02)
- `==`가 참조 타입에서는 참조 값(어느 객체인지)을 비교한다는 점. 이 강의에서 문자열에 적용해 본다.
- `char`가 16비트 정수형이고 `'A' + 1`이 `int`가 되는 이유(J02 단원의 형변환과 승격).

## 개념과 배경

### 문자열은 객체이고, 그 객체는 바뀌지 않는다

`String`은 기본형이 아니라 클래스다. 문자열 변수는 값 자체가 아니라 힙에 있는 `String` 객체를 가리키는 참조를 담는다. 따라서 [배열에서 본 별칭 문제](lesson:J04-L02)가 문자열에도 그대로 적용된다. 다만 배열과 결정적으로 다른 점이 있다. `String` 객체는 만들어진 뒤 내용이 절대 바뀌지 않는다. 이 성질을 **불변성**(immutability)이라 한다. 클래스에 내용을 바꾸는 메서드가 없고 내부 상태도 외부에 노출하지 않도록 설계했기 때문에 성립하는, `String` 클래스의 설계 계약이다.

"바뀌지 않는다"를 정확히 이해하려면 두 가지를 분리해야 한다. 변수는 언제든 다른 객체를 가리키도록 바꿀 수 있다(`s = "new";`). 그러나 객체 자체의 문자 배열은 바꿀 수 없다. `s.toUpperCase()`, `s.replace(...)`, `s.concat(...)`, `s.substring(...)`, `s.trim()`은 모두 **결과를 담은 새 객체를 반환**하고, `s`가 가리키던 객체는 그대로다.

### 왜 불변으로 설계했는가

불변 객체는 다음 이득을 준다. 이유를 알면 이후 단원(해시 컬렉션, 동시성)에서 같은 논리를 다시 만난다.

| 이득 | 설명 |
|---|---|
| 안전한 공유 | 여러 참조가 같은 객체를 가리켜도 누군가 내용을 바꿔 다른 쪽이 영향받는 일이 없다. 배열 별칭 문제가 구조적으로 사라진다. |
| 해시 키로 안전 | 내용이 바뀌지 않으므로 해시 코드가 변하지 않는다. `HashMap` 키로 쓰기에 적합하다(J10 단원). |
| 보안과 검증 | 파일 경로나 클래스 이름처럼 검증을 통과한 문자열이 검증 이후에 바뀌는 일이 없다. |
| 스레드 안전 | 읽기만 하는 객체는 동기화 없이 여러 스레드가 공유할 수 있다(J15 단원). |
| 리터럴 공유 | 같은 내용의 리터럴을 하나의 객체로 공유할 수 있다. 아래 문자열 풀이 이것이다. |

대가는 비용이다. 내용을 조금 바꿀 때마다 새 객체가 필요하다. 이 비용이 커지는 상황과 대응은 [StringBuilder와 문자열 처리 비용](lesson:J04-L05)에서 다룬다.

## 문법과 사용법

### 반환 규칙: 결과는 반드시 받아야 한다

문자열을 "수정하는 것처럼 보이는" 메서드는 모두 같은 규칙을 따른다.

```java
String s = "  Java  ";
s.trim();                 // 새 객체가 만들어지지만 버려진다. s는 그대로다.
s = s.trim();             // 새 객체를 s가 가리키게 해야 효과가 있다.
String t = s.toUpperCase().replace('J', 'j');   // 체이닝: 앞 결과 객체에 다음 메서드를 호출한다.
```

자주 쓰는 메서드와 반환 규칙은 다음과 같다. 정확한 계약은 [String Javadoc](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html)에서 확인한다.

| 메서드 | 반환 | 비고 |
|---|---|---|
| `length()` | `int` | UTF-16 코드 유닛의 개수 |
| `charAt(i)` | `char` | `0 <= i < length()`가 아니면 `StringIndexOutOfBoundsException` |
| `substring(b, e)` | `String` | `b` 포함, `e` 제외. `0 <= b <= e <= length()` |
| `indexOf(x)` | `int` | 없으면 `-1`. 첫 위치 |
| `contains(x)`, `startsWith(x)` | `boolean` | |
| `isEmpty()` | `boolean` | 길이가 0인지. `null`에는 호출할 수 없다 |
| `trim()`, `strip()` | `String` | 앞뒤 공백 제거 |
| `toUpperCase()`, `toLowerCase()` | `String` | 새 문자열(내용이 같더라도 새 객체인지는 보장하지 않는다) |
| `replace(a, b)` | `String` | 모든 일치를 치환. 정규식이 아니다 |
| `concat(x)`, `+` | `String` | 연결 |
| `equals(o)` | `boolean` | 내용 비교 |
| `compareTo(o)` | `int` | 사전식 비교 |

`toUpperCase` 행의 "내용이 같더라도 새 객체인지는 보장하지 않는다"는 중요하다. `"java".toLowerCase()`는 바꿀 것이 없으므로 구현에 따라 같은 객체를 돌려줄 수 있다. 그 사실을 코드가 의존해서는 안 된다. 결과가 "내용상 올바른 문자열"이라는 것만 믿는다.

### 동등성 비교 세 가지

```java
String a = "apple";
String b = "Apple";
a.equals(b);               // false: 대소문자까지 같아야 한다
a.equalsIgnoreCase(b);     // true: 대소문자를 무시한다
a.compareTo("banana");     // 음수: 사전식으로 앞이다
```

`compareTo`의 반환값은 "음수, 0, 양수"라는 부호만 의미 있게 쓰는 것이 좋다. `String.compareTo`의 Javadoc은 반환값을 첫 번째로 다른 위치의 `char` 차이, 한쪽이 다른 쪽의 접두어이면 길이 차이로 정확히 정의한다. 그러나 `compareTo`의 일반 계약(`Comparable`)이 약속하는 것은 부호뿐이고, 다른 타입이나 다른 비교 방식으로 바꾸면 크기는 달라진다. 그래서 코드는 `compareTo(x) < 0`처럼 부호만 검사하는 것이 안전하다.

`null` 문자열에 `.equals`를 호출하면 `NullPointerException`이다. 비교 대상 중 하나가 상수이면 상수를 앞에 둔다(`"yes".equals(input)`). 이 호출은 `input`이 `null`이어도 `false`를 반환한다.

## 동작 원리

### 스택, 힙, 문자열 풀

다음 코드의 메모리 상태를 그려 보자.

```java
String a = "ab";
String b = "ab";
String c = new String("ab");
```

```mermaid
flowchart LR
  subgraph STACK["스택 프레임(main)"]
    A["a"]
    B["b"]
    C["c"]
  end
  subgraph HEAP["힙"]
    S1["String 객체 ab 리터럴 객체"]
    S2["String 객체 ab new로 만든 객체"]
  end
  A --> S1
  B --> S1
  C --> S2
  POOL["문자열 풀 인턴된 문자열의 조회 표"]
  POOL -.-> S1
```

`a`와 `b`는 같은 객체를 가리키고, `c`는 내용이 같은 다른 객체를 가리킨다. 그래서 `a == b`는 `true`, `a == c`는 `false`이며 `a.equals(c)`는 `true`다. 이 그림의 어느 부분이 언어 명세의 약속이고 어느 부분이 구현인지 구분해 보자.

**명세가 보장하는 것** ([JLS 3.10.5](https://docs.oracle.com/javase/specs/jls/se17/html/jls-3.html#jls-3.10.5))

- 문자열 리터럴은 `String` 객체를 가리키는 참조이며, 내용이 같은 리터럴(컴파일 타임 상수식 결과 포함)은 **같은 객체**를 가리킨다. 이것을 인턴(intern)되었다고 한다.
- `new String(...)`은 항상 새 객체를 만든다(JLS 15.9.4).
- 상수식이 아닌 문자열 연결(`+`)의 결과는 실행 시점에 새로 만들어진 객체이므로 리터럴과 다른 객체다(JLS 15.18.1). 연결이 아닌 메서드 호출 결과(`toLowerCase`, `substring` 등)가 새 객체인지는 명세가 정하지 않는다. 아래 구현 세부사항을 본다.
- `s.intern()`은 `s`와 내용이 같은 풀의 대표 객체를 반환한다. 풀에 같은 내용이 이미 있으면 그 객체를, 없으면 `s`를 등록해 반환한다(`String.intern` Javadoc).

**구현 세부사항** (HotSpot JVM 기준이며 명세가 요구하지 않는다)

- 풀이 어디에 있는지. 오래된 JVM은 영구 영역에 두었고 Java 7 이후 HotSpot은 일반 힙에 둔다. 풀에서 놓여난 문자열이 GC로 회수되는지, 풀의 크기를 조정하는 옵션이 무엇인지도 JVM마다 다르다.
- `String` 내부 표현. Java 9 이후 HotSpot은 Latin-1 문자만 있는 문자열을 `byte[]` 한 바이트씩으로 저장하는 압축 문자열(compact strings)을 쓴다. 이것은 성능 최적화이며 `length()`나 `charAt` 결과에 영향을 주지 않는다.
- 어떤 메서드가 "바꿀 것이 없을 때 같은 객체를 반환"하는지.

시험에서나 실무에서나 `==`로 문자열 내용을 비교하는 코드는 "명세상 보장된 경우에 우연히 맞는" 코드다. 내용 비교는 `equals`로 한다.

### 컴파일 타임 상수식과 런타임 연결

문자열 연결 `+`의 결과가 어느 객체인지는 **컴파일러가 값을 미리 알 수 있는가**로 갈린다. 피연산자가 모두 리터럴이거나 `final`이면서 상수식으로 초기화된 변수(상수 변수)이면 그 식은 컴파일 타임 상수식이고([JLS 15.29](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.29)), 결과는 인턴된 리터럴과 같은 객체다. 하나라도 일반 변수이거나 메서드 호출 결과이면 실행 시점에 새 `String`이 만들어진다.

```mermaid
flowchart LR
  EXPR["문자열 연결식"] --> Q{"모든 피연산자가 상수식인가"}
  Q -->|"예: a와 b 리터럴, final 상수 변수"| CT["컴파일 타임에 값 확정, 풀의 객체 재사용"]
  Q -->|"아니오: 일반 변수, 메서드 호출 결과"| RT["실행 시점에 새 String 객체 생성"]
  CT --> R1["== 리터럴 결과: true"]
  RT --> R2["== 리터럴 결과: false, intern 호출 시 true"]
```

### char와 UTF-16 코드 유닛

`String`은 개념적으로 UTF-16 코드 유닛(16비트 값)의 시퀀스다. `char`는 정확히 코드 유닛 하나를 담는 16비트 부호 없는 정수형이다. 유니코드 문자(코드 포인트)는 U+0000부터 U+10FFFF까지인데, U+FFFF 이하(기본 다국어 평면, BMP)는 코드 유닛 1개로, 그 위의 **보충 문자**는 서로 쌍을 이루는 코드 유닛 2개(상위 서로게이트, 하위 서로게이트)로 표현된다. 한글 음절과 대부분의 일상 문자는 BMP에 있고, 이모지 대부분은 보충 문자다.

따라서 다음이 성립한다(이는 `String`과 `Character` Javadoc이 정의하는 명세다).

- `length()`는 코드 유닛 수다. 보충 문자는 1글자이지만 `length()`에 2를 더한다.
- `charAt(i)`는 `i`번째 코드 유닛을 반환한다. 보충 문자의 절반(서로게이트)일 수 있다.
- 코드 포인트 단위로 다루려면 `codePointCount`, `codePointAt`, `codePoints()`를 쓴다.

알고리즘 문제의 입력이 영문·숫자라면 둘이 같으므로 문제가 드러나지 않는다. 그래서 실무에서 사용자 입력을 처리할 때 처음 문제가 된다.

## 실행 예제

### 불변성: 메서드는 새 객체를 반환한다

{{example:J04-L04-X01}}

첫 줄 `버린 뒤: java`는 `s.toUpperCase();`의 반환값을 버리면 아무 변화도 없음을 보여 준다. 대문자 문자열 `JAVA`는 만들어졌지만 아무 변수도 가리키지 않아 곧 쓰레기가 된다. `upper`에 받았을 때만 `JAVA`를 쓸 수 있고 `s`는 여전히 `java`다.

핵심은 마지막 세 줄이다. `alias = s`로 같은 객체에 참조를 하나 더 만든 뒤 `s = s.concat("17")`을 실행하면 `s`는 새 객체 `java17`을 가리키고 `alias`는 옛 객체 `java`를 그대로 가리킨다. 배열이었다면 `alias`도 함께 바뀌었을 상황인데, 문자열은 객체가 바뀌지 않으므로 별칭이 있어도 안전하다. `replace('a', 'o')`가 `jovo`라는 새 문자열을 만들고도 `alias`가 `java`인 것도 같은 원리다.

### 리터럴, 상수식, 실행 시점 연결의 ==

{{example:J04-L04-X02}}

각 줄을 메모리 모델로 읽는다. `a`와 `b`는 같은 리터럴이라 같은 객체이므로 `a == b`는 `true`다. `"a" + "b"`는 상수식이라 컴파일 타임에 `"ab"`로 확정되어 같은 객체이고(`a == c`), `final String fixed = "a"`는 상수 변수라서 `fixed + "b"`도 상수식이다(`a == e`). 반면 `half`는 `final`이 아니므로 `half + "b"`는 실행 시점에 새 `String`을 만들어 `a == d`가 `false`가 된다. `new String("ab")`는 언제나 새 객체다(`a == f`).

`d.intern()`은 풀의 대표 객체, 즉 `a`가 가리키는 객체를 돌려주므로 `a == d.intern()`은 `true`가 된다. 세 번째 줄만 보고 "`==`가 항상 `false`"라고 일반화하면 안 된다. 같은 내용의 문자열에서 `==`가 `true`인지는 어떻게 만들어졌는지에 달려 있고, 이 때문에 `==`는 내용 비교 수단이 될 수 없다. 모든 쌍에서 `equals`는 `true`다.

### 비교 메서드의 반환값

{{example:J04-L04-X03}}

`compareTo`가 반환한 `-1`은 `'a' - 'b'`, `-2`는 `'p' - 'r'`이다. `"app".compareTo("apple")`의 `-2`는 앞 세 글자가 같아 길이 차이(`3 - 5`)가 되었기 때문이다. `"Zebra".compareTo("apple")`이 `-7`인 것은 대문자 `'Z'`(90)가 소문자 `'a'`(97)보다 작은 값이라서다. `compareTo`는 코드 유닛 값 기준이어서 사람이 기대하는 사전 순서나 언어별 정렬 순서와 다를 수 있다. 로캘에 맞는 정렬은 `java.text.Collator`의 영역으로, 이 강의의 범위를 벗어난다.

`"Yes".equals("yes")`는 `false`이고 `equalsIgnoreCase`는 `true`다. 마지막 줄 `"yes".equals(missing)`은 `missing`이 `null`이어도 예외 없이 `false`다. 반대로 `missing.equals("yes")`였다면 `NullPointerException`이다.

### char와 코드 유닛

{{example:J04-L04-X04}}

`smile`에 담은 U+1F600(웃는 얼굴 이모지)은 눈에는 글자 하나지만 `length()`는 `2`이고 `codePointCount`는 `1`이다. `charAt(0)`이 `55357`(0xD83D)로 상위 서로게이트이며 `codePointAt(0)`은 두 유닛을 합쳐 `128512`(0x1F600)를 해석한다. `StringBuilder.reverse`는 Javadoc 명세에 따라 서로게이트 쌍을 하나의 문자로 취급해 쌍의 순서를 유지하므로, 문자 하나뿐인 문자열을 뒤집은 결과가 원래 문자열과 같다(`reverse 보존  : true`). 반면 `charAt`으로 얻은 두 코드 유닛의 순서를 직접 바꾸면 하위 서로게이트가 앞에 오는 잘못된 순서가 되어 원래 문자와 달라진다(`charAt 뒤집기 : false`). 두 결과 모두 길이는 2이므로 길이만 보고는 쌍이 깨졌는지 알 수 없다. 한글 "한글"은 BMP 문자 두 개이므로 `length()`가 `2`다.

마지막 두 줄은 `char`가 정수라는 점을 다시 확인한다. `'A' + 1`은 `int` 66이고, `char`로 되돌리려면 `(char)` 캐스트가 필요하다. 소스에 보충 문자를 글자 그대로 쓰지 않고 유니코드 이스케이프(`\uD83D\uDE00`)로 쓴 것은 소스 파일 인코딩과 무관하게 같은 결과를 내기 위해서다. 이스케이프는 UTF-16 코드 유닛 두 개를 차례로 적은 것이다.

## 오류 예제

{{example:J04-L04-X05}}

`word.charAt(word.length())`는 마지막 유효 인덱스(`length() - 1`)보다 1 큰 위치를 읽는다. 배열의 `ArrayIndexOutOfBoundsException`과 같은 종류의 실수이며 예외 타입만 `StringIndexOutOfBoundsException`이다. 이 강의의 실행 환경(JDK 17)에서 메시지는 다음과 같다.

```
Exception in thread "main" java.lang.StringIndexOutOfBoundsException: String index out of range: 3
	at java.base/java.lang.StringLatin1.charAt(StringLatin1.java:48)
	at java.base/java.lang.String.charAt(String.java:1517)
	at Main.main(Main.java:6)
```

메시지 문구와 스택 맨 위의 내부 클래스 이름(`StringLatin1`)은 JDK 버전에 따라 다르다. 변하지 않는 읽는 법은 두 가지다. 예외 타입이 "인덱스 범위 위반"임을 알려 주고, 스택에서 **자신의 코드가 처음 나오는 줄**(`Main.main(Main.java:6)`)이 원인 위치라는 것이다. `String.charAt` 내부 줄은 라이브러리가 검사에서 던진 위치일 뿐이다.

## 흔한 오해와 실패 원인

**오해 1. "`==`는 문자열에서도 같은 내용이면 `true`다."** 리터럴끼리는 풀 덕분에 `true`가 나오는 경우가 많아 한동안 맞는 것처럼 보인다. 그러나 입력으로 받은 문자열, 연결로 만든 문자열, `substring`·`new String` 결과는 내용이 같아도 다른 객체인 경우가 있다. 테스트에서는 리터럴로 통과하고 실제 입력에서 실패하는 버그가 전형이다. 내용 비교는 항상 `equals`다.

**오해 2. "문자열 풀 때문에 `new String("ab")`도 풀을 쓴다."** `new`는 항상 새 객체를 만든다. 인자로 쓰인 리터럴 `"ab"`는 풀에 있지만, 새 객체는 풀의 객체와 별개다. 불변 객체의 복사본을 만드는 이 생성자는 거의 쓸 이유가 없다.

**오해 3. "`s.toUpperCase()`를 호출하면 `s`가 대문자가 된다."** 불변성을 모르는 가장 흔한 실수다. 반환값을 받지 않으면 효과가 없다. 컴파일러가 경고를 주지 않으므로 IDE의 "결과가 사용되지 않음" 검사를 켜 두면 도움이 된다.

**오해 4. "`final String s`면 문자열 내용을 못 바꾸니까 `final`을 붙여야 불변이다."** 불변성은 `String` 객체의 성질이고, `final`은 변수가 다른 객체를 가리키지 못하게 하는 것이다. 둘은 별개다. 다만 위 X02처럼 `final`이 초기화식이 상수식일 때는 연결 결과를 컴파일 타임 상수로 만드는 부수 효과가 있다.

**오해 5. "`length()`는 글자 수다."** 코드 유닛 수다. 이모지나 일부 한자가 섞인 입력에서 `length()`로 글자 수를 제한하거나 `charAt`으로 한 글자씩 자르면 문자가 깨질 수 있다. 사용자 입력의 "글자 수" 규칙이 필요하면 `codePointCount`를 쓰고, 알고리즘 문제처럼 입력이 영문 소문자로 보장될 때만 `charAt` 순회를 안심하고 쓴다.

**오해 6. "`compareTo`가 반환한 값의 크기에 의미가 있다."** `String.compareTo`는 Javadoc이 문자 차이나 길이 차이를 반환한다고 정해 두었지만, 이는 `String`에 한정된 정의이고 `compareTo` 일반 계약이 약속하는 것은 부호뿐이다. 값의 크기에 기대는 코드는 비교 대상을 다른 타입이나 `compareToIgnoreCase`로 바꾸는 순간 깨질 수 있으므로 부호만 쓴다. 비슷한 이유로 두 정수의 비교 결과를 `x - y`처럼 뺄셈으로 만드는 코드는 정수 오버플로로 부호가 뒤집힐 수 있으므로(J02 단원의 오버플로) 부호 비교를 습관으로 한다.

## 실무 적용과 한계

- 입력 검증에서는 `equals`에 상수를 앞세우는 형태(`"ADMIN".equals(role)`)와 `Objects.equals(a, b)`가 `null`에 안전한 비교로 쓰인다. `Objects.equals`는 J10 단원에서 `equals`·`hashCode` 계약과 함께 다시 만난다.
- 대소문자 무시 비교는 사용자가 입력하는 명령어, 확장자 등에서 `equalsIgnoreCase`를 쓴다. 단, 언어별 대소문자 규칙(예: 터키어 i)이 필요한 국제화 요구에서는 충분하지 않다. 로그인 ID처럼 정확한 정책이 필요하면 정규화 규칙을 먼저 정한다.
- 민감 정보(비밀번호)를 `String`에 담으면 내용을 덮어쓸 수 없어 메모리에 오래 남는다. 이 때문에 Java 표준 API 일부는 `char[]`를 쓴다. 불변성의 이면이다.
- 문자열 풀과 `intern()`은 메모리 절약 도구로 설명되지만 오용 시 오히려 부담이 된다. 일반 애플리케이션 코드에서 `intern()`을 직접 호출해야 하는 경우는 드물고, 호출한다면 측정으로 근거를 만든다.
- 이 강의의 `==` 결과는 모두 "명세가 보장하는 인턴 규칙"을 근거로 했다. JVM 구현이 달라져도 이 결과는 바뀌지 않는다. 반대로 "풀이 힙의 어디에 있는가", "압축 문자열이 몇 바이트를 쓰는가"는 구현 세부사항이어서 코드가 의존해서는 안 된다.

## 자기 설명 확인 문제

**Q1.** `String s = "java"; String t = s; s = s.toUpperCase();`를 실행한 뒤 `t`가 여전히 `"java"`인 이유를 불변성과 참조의 관점에서 설명하라.

<details><summary>모범 설명 보기</summary>

`t = s`로 두 변수가 같은 `String` 객체를 가리킨다. `toUpperCase()`는 그 객체를 수정하지 않고 대문자 내용의 새 객체를 만들어 반환한다. `s = ...`는 변수 `s`가 가리키는 대상을 새 객체로 바꿀 뿐이므로 `t`는 변경 없이 옛 객체를 가리킨다. 객체가 바뀌지 않는 불변 객체는 별칭이 있어도 서로 영향을 주지 않는다.

</details>

**Q2.** `String a = "ab"; String h = "a"; String b = h + "b";`에서 `a == b`가 `false`인데 `final String h = "a";`로 바꾸면 `true`가 되는 이유는 무엇인가?

<details><summary>모범 설명 보기</summary>

일반 변수 `h`를 포함한 연결은 컴파일러가 값을 알 수 없어 실행 시점에 새 `String`을 만든다. 이 객체는 풀의 `"ab"`와 다른 객체다. `final`이고 상수식으로 초기화된 상수 변수는 컴파일 타임 상수식에 쓸 수 있으므로 `h + "b"` 전체가 컴파일 타임에 `"ab"`로 확정되고, 리터럴과 같은 인턴된 객체가 된다. 이는 JLS가 상수식 결과를 인턴된다고 보장하기 때문에 성립한다.

</details>

**Q3.** 문자열 내용을 비교할 때 `==`를 쓰면 안 되는 이유를 "명세가 보장하는 것"과 "구현 세부사항"을 구분해서 설명하라.

<details><summary>모범 설명 보기</summary>

`==`는 같은 객체인지를 묻는다. 명세가 같은 객체를 보장하는 경우는 리터럴과 컴파일 타임 상수식 결과, `intern()` 결과로 한정된다. 입력, 연결, `substring` 등으로 만든 문자열은 내용이 같아도 다른 객체일 수 있고, 메서드가 우연히 같은 객체를 돌려주는 경우는 구현 세부사항이어서 보장되지 않는다. 코드가 같은 객체인지에 기대면 JVM 버전이나 입력 경로에 따라 결과가 달라질 수 있으므로, 내용 비교는 `equals`로 한다.

</details>

**Q4.** 이모지 한 글자가 든 문자열의 `length()`가 2인 이유와, 글자 수를 정확히 세려면 무엇을 써야 하는지 설명하라.

<details><summary>모범 설명 보기</summary>

`String`은 UTF-16 코드 유닛의 시퀀스이고 `length()`는 그 유닛 수를 센다. U+FFFF를 넘는 보충 문자는 상위·하위 서로게이트 두 유닛으로 표현되므로 글자 하나가 길이 2를 차지한다. 코드 포인트 수가 필요하면 `codePointCount(0, s.length())`나 `s.codePoints().count()`를 쓴다.

</details>

## 관련 실습

- [J04-E04 String 동등성과 불변성 판별](exercise:J04-E04): 문자열 풀과 불변성을 근거로 `==`와 `equals`의 결과, 메서드 호출 뒤의 변수 상태를 예측한다. 이 강의의 실행 예제 X01과 X02를 먼저 손으로 풀어 본 뒤 풀면 좋다.

문자열 연결이 반복될 때의 비용은 [StringBuilder와 문자열 처리 비용](lesson:J04-L05)에서 이어진다.

## 참고 자료

- [JLS SE 17, 3.10.5 String Literals](https://docs.oracle.com/javase/specs/jls/se17/html/jls-3.html#jls-3.10.5): 리터럴의 인턴 보장
- [JLS SE 17, 15.21.3 Reference Equality Operators](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.21.3): 참조 타입 `==`의 의미
- [JLS SE 17, 15.29 Constant Expressions](https://docs.oracle.com/javase/specs/jls/se17/html/jls-15.html#jls-15.29): 상수식의 정의
- [Java SE 17 API: String](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/String.html)
- [Java SE 17 API: Character](https://docs.oracle.com/en/java/javase/17/docs/api/java.base/java/lang/Character.html): 서로게이트와 코드 포인트
